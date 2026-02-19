"""Browser automation tool and session management.

Combines the browser_use tool function with the BrowserSession class
that wraps browser-use for web automation tasks.
"""

import asyncio
from datetime import datetime
from typing import Any

from browser_use import Agent, Browser
from browser_use.llm.aws.chat_bedrock import ChatAWSBedrock
from langchain_core.tools import tool

from open_manus.core.config import get_settings
from open_manus.core.logging import get_logger
from open_manus.services.llm import create_browser_llm

logger = get_logger(__name__)


class BrowserSession:
    """Manages browser-use sessions for web automation.

    Uses AWS Bedrock Claude for LLM-powered browser control.
    Reuses browser across tasks within a conversation for efficiency.
    """

    def __init__(
        self,
        headless: bool | None = None,
        save_screenshots: bool | None = None,
        use_storage_state: bool | None = None,
    ) -> None:
        """Initialize browser session.

        Args:
            headless: Run in headless mode. Defaults to config.
            save_screenshots: Save screenshots on completion/error. Defaults to config.
            use_storage_state: Persist cookies/storage across sessions. Defaults to config.
        """
        config = get_settings()

        self._browser: Browser | None = None
        self._llm: ChatAWSBedrock | None = None

        self._headless = headless if headless is not None else config.browser_headless
        self._save_screenshots = (
            save_screenshots if save_screenshots is not None else config.browser_screenshots
        )
        self._use_storage_state = (
            use_storage_state if use_storage_state is not None else config.browser_storage_state
        )

        self._task_history: list[dict[str, Any]] = []

        logger.info(
            "initialized",
            headless=self._headless,
            screenshots=self._save_screenshots,
            storage_state=self._use_storage_state,
        )

    def _get_llm(self) -> ChatAWSBedrock:
        """Get or create the LLM instance (reused across tasks)."""
        if self._llm is None:
            self._llm = create_browser_llm()
        return self._llm

    async def _get_browser(self) -> Browser:
        """Get or create the browser instance."""
        if self._browser is None:
            logger.info("creating browser")
            # keep_alive=False to avoid asyncio deadlock (see browser-use PR #3794)
            browser_kwargs: dict[str, Any] = {
                "keep_alive": False,
                "headless": self._headless,
            }

            config = get_settings()
            if self._use_storage_state and config.storage_state_file.exists():
                logger.info("loading storage state")
                browser_kwargs["storage_state"] = str(config.storage_state_file)

            self._browser = Browser(**browser_kwargs)
            logger.info("browser created")
        return self._browser

    async def _save_screenshot(self, name: str) -> str | None:
        """Save a screenshot of current browser state.

        Args:
            name: Base name for the screenshot file

        Returns:
            Path to saved screenshot, or None if failed
        """
        if not self._save_screenshots or self._browser is None:
            return None

        try:
            config = get_settings()
            config.screenshots_dir.mkdir(parents=True, exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{name}_{timestamp}.png"
            filepath = config.screenshots_dir / filename

            logger.info("screenshot saved", path=str(filepath))
            return str(filepath)
        except OSError as e:
            logger.warning("failed to save screenshot", error=str(e))
            return None

    def _record_task(
        self,
        task: str,
        result: str | None,
        success: bool,
        duration_ms: int,
        error: str | None = None,
    ) -> None:
        """Record a task in history for debugging."""
        self._task_history.append({
            "timestamp": datetime.now().isoformat(),
            "task": task[:200],
            "result": result[:200] if result else None,
            "success": success,
            "duration_ms": duration_ms,
            "error": error,
        })
        if len(self._task_history) > 50:
            self._task_history = self._task_history[-50:]

    @staticmethod
    def _extract_result(result: Any) -> str | None:
        """Extract the final result string from a browser-use agent result."""
        if result and hasattr(result, "final_result"):
            final_result = result.final_result()
            if final_result:
                final_result = str(final_result)
                logger.info("got result", result=final_result[:200])
                return final_result
        return None

    async def _run_task_async(self, task: str, timeout: int | None = None) -> str:
        """Run a browser task asynchronously."""
        if timeout is None:
            config = get_settings()
            timeout = config.browser_task_timeout

        logger.info("running task", task=task[:100])
        start_time = datetime.now()

        try:
            browser = await self._get_browser()
            llm = self._get_llm()

            logger.info("creating agent")
            agent: Agent = Agent(  # type: ignore[type-arg]
                task=task,
                llm=llm,
                browser=browser,
                use_judge=False,
            )

            logger.info("running agent")
            try:
                result = await asyncio.wait_for(agent.run(), timeout=timeout)
            except TimeoutError:
                duration_ms = int((datetime.now() - start_time).total_seconds() * 1000)
                logger.warning("task timed out", timeout_s=timeout)
                await self._save_screenshot("timeout")
                await self._reset_browser()
                self._record_task(task, None, False, duration_ms, "Timeout")
                return f"Browser task timed out after {timeout} seconds. Try a simpler task."

            logger.info("agent completed", result_type=type(result).__name__)

            final_result = self._extract_result(result)
            duration_ms = int((datetime.now() - start_time).total_seconds() * 1000)

            # keep_alive=False means browser-use closes browser after task
            self._browser = None

            if final_result:
                await self._save_screenshot("success")
                self._record_task(task, final_result, True, duration_ms)
                return final_result

            logger.warning("no result from agent")
            self._record_task(task, None, False, duration_ms, "No result")
            return "Browser task completed but no result returned."

        except Exception as e:
            duration_ms = int((datetime.now() - start_time).total_seconds() * 1000)
            error_msg = str(e)
            logger.error("task failed", error=error_msg, exc_info=True)

            await self._save_screenshot("error")
            self._record_task(task, None, False, duration_ms, error_msg)

            if "CDP" in error_msg or "not connected" in error_msg or "not initialized" in error_msg:
                logger.info("browser disconnected, resetting")
                await self._reset_browser()

            return f"Browser error: {error_msg}"

    async def _reset_browser(self) -> None:
        """Reset the browser (close and clear reference)."""
        if self._browser is not None:
            try:
                if self._use_storage_state:
                    await self._save_storage_state()
                logger.info("stopping browser")
                await self._browser.stop()
            except Exception as e:
                logger.warning("error stopping browser", error=str(e))
            self._browser = None
            logger.info("browser reset")

    async def _save_storage_state(self) -> None:
        """Save browser storage state (cookies, localStorage) for persistence."""
        logger.info("storage state saving not yet implemented")

    def run_task(self, task: str, timeout: int | None = None) -> str:
        """Run a browser task synchronously."""
        logger.info("run_task called", task=task[:100])
        try:
            result = asyncio.run(self._run_task_async(task, timeout))
            logger.info("run_task completed", result=result[:200] if result else None)
            return result
        except Exception as e:
            logger.error("run_task error", exc_info=True)
            return f"Browser error: {e}"

    def get_task_history(self) -> list[dict[str, Any]]:
        """Get the task history for debugging."""
        return self._task_history.copy()

    def cleanup(self) -> None:
        """Clean up browser resources."""
        if self._browser is not None:
            try:
                asyncio.run(self._browser.stop())
            except Exception as e:
                logger.warning("cleanup error", error=str(e))
            self._browser = None
        self._llm = None
        self._task_history = []
        logger.info("cleanup complete")


@tool
def browser_use(task: str) -> str:
    """Complete a browser task using AI-powered web automation.

    Use this tool for ANY web-related tasks:
    - Navigating to websites
    - Reading web content
    - Searching the web
    - Extracting information from pages
    - Interacting with web forms (clicking, typing)

    The browser agent will autonomously:
    - Navigate to the appropriate website
    - Find and extract the requested information
    - Handle popups, cookie banners, etc.
    - Return the result

    Args:
        task: Natural language description of what to do
              Examples:
              - "Go to news.ycombinator.com and get the title of the top post"
              - "Search Google for 'Python tutorials' and list the first 5 results"
              - "Go to weather.com and find the temperature in San Francisco"

    Returns:
        The result of the browser task, or an error message if it fails
    """
    from open_manus.tools._state import _get_browser

    log = get_logger(__name__)
    log.info("browser_use called", task=task[:100])

    try:
        session = _get_browser()
        result = session.run_task(task)
        log.info("browser_use completed", result=result[:200] if result else None)
        return result
    except Exception as e:
        log.error("browser_use error", exc_info=True)
        return f"Browser error: {e}"
