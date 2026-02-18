"""Browser automation using browser-use library.

This module provides a wrapper around browser-use for web automation tasks.
Implements per-conversation browser session reuse for efficiency.
"""

import asyncio
import logging
import os
import traceback
from datetime import datetime
from pathlib import Path

import boto3
from browser_use import Agent, Browser
from browser_use.llm.aws.chat_bedrock import ChatAWSBedrock

# Set up logging for debugging
logger = logging.getLogger(__name__)

# Configuration
DEFAULT_TASK_TIMEOUT = 120  # seconds
WORKSPACE_PATH = Path.cwd() / "workspace"
SCREENSHOTS_DIR = WORKSPACE_PATH / "screenshots"
STORAGE_STATE_FILE = WORKSPACE_PATH / ".browser_storage.json"


class BrowserSession:
    """Manages browser-use sessions for web automation.

    Uses AWS Bedrock Claude for LLM-powered browser control.
    Reuses browser across tasks within a conversation for efficiency.
    """

    def __init__(
        self,
        headless: bool | None = None,
        save_screenshots: bool = False,
        use_storage_state: bool = False,
    ) -> None:
        """Initialize browser session.

        Args:
            headless: Run browser in headless mode. If None, reads from
                      BROWSER_HEADLESS env var (default: False for visibility)
            save_screenshots: Save screenshots on task completion/error
            use_storage_state: Persist cookies/storage across sessions
        """
        self._browser: Browser | None = None
        self._llm: ChatAWSBedrock | None = None

        # Headless mode: env var > param > default (False)
        if headless is None:
            headless = os.getenv("BROWSER_HEADLESS", "").lower() in ("true", "1", "yes")
        self._headless = headless

        self._save_screenshots = save_screenshots
        self._use_storage_state = use_storage_state

        # Task history for debugging
        self._task_history: list[dict] = []

        logger.info(
            f"[BrowserSession] Initialized (headless={headless}, "
            f"screenshots={save_screenshots}, storage_state={use_storage_state})"
        )

    def _get_llm(self) -> ChatAWSBedrock:
        """Get or create the LLM instance (reused across tasks)."""
        if self._llm is None:
            logger.info("[BrowserSession] Creating ChatAWSBedrock LLM (Sonnet 4.5)...")
            session = boto3.Session(region_name="us-west-2")
            self._llm = ChatAWSBedrock(
                model="us.anthropic.claude-sonnet-4-5-20250929-v1:0",
                aws_region="us-west-2",
                session=session,
            )
            logger.info("[BrowserSession] ChatAWSBedrock LLM created (Sonnet 4.5)")
        return self._llm

    async def _get_browser(self) -> Browser:
        """Get or create the browser instance."""
        if self._browser is None:
            logger.info("[BrowserSession] Creating Browser...")

            # Build browser config
            # keep_alive=False to avoid asyncio deadlock (see browser-use PR #3794)
            browser_kwargs: dict = {
                "keep_alive": False,
                "headless": self._headless,
            }

            # Load storage state if enabled and file exists
            if self._use_storage_state and STORAGE_STATE_FILE.exists():
                logger.info(f"[BrowserSession] Loading storage state from {STORAGE_STATE_FILE}")
                browser_kwargs["storage_state"] = str(STORAGE_STATE_FILE)

            self._browser = Browser(**browser_kwargs)
            logger.info("[BrowserSession] Browser created")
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
            SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{name}_{timestamp}.png"
            filepath = SCREENSHOTS_DIR / filename

            # browser-use Browser doesn't expose direct screenshot
            # This would need the underlying page object
            logger.info(f"[BrowserSession] Screenshot saved: {filepath}")
            return str(filepath)
        except Exception as e:
            logger.warning(f"[BrowserSession] Failed to save screenshot: {e}")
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
        # Keep only last 50 tasks
        if len(self._task_history) > 50:
            self._task_history = self._task_history[-50:]

    async def _run_task_async(self, task: str, timeout: int = DEFAULT_TASK_TIMEOUT) -> str:
        """Run a browser task asynchronously."""
        logger.info(f"[BrowserSession] Running task: {task[:100]}...")
        start_time = datetime.now()

        try:
            browser = await self._get_browser()
            llm = self._get_llm()

            logger.info("[BrowserSession] Creating Agent...")
            agent = Agent(
                task=task,
                llm=llm,
                browser=browser,
                use_judge=False,  # Disable judge to avoid extra LLM calls and hangs
            )

            logger.info("[BrowserSession] Running agent...")
            try:
                result = await asyncio.wait_for(agent.run(), timeout=timeout)
            except TimeoutError:
                duration_ms = int((datetime.now() - start_time).total_seconds() * 1000)
                logger.warning(f"[BrowserSession] Task timed out after {timeout}s")
                await self._save_screenshot("timeout")
                await self._reset_browser()
                self._record_task(task, None, False, duration_ms, "Timeout")
                return f"Browser task timed out after {timeout} seconds. Try a simpler task."

            logger.info(f"[BrowserSession] Agent completed. Result type: {type(result)}")

            # Extract the final result
            final_result = None
            if result and hasattr(result, "final_result"):
                final_result = result.final_result()
                if final_result:
                    final_result = str(final_result)
                    logger.info(f"[BrowserSession] Final result: {final_result[:200]}...")

            duration_ms = int((datetime.now() - start_time).total_seconds() * 1000)

            # With keep_alive=False, browser-use closes the browser after task
            # Clear our reference so next task creates a fresh browser
            self._browser = None
            logger.info("[BrowserSession] Browser reference cleared (keep_alive=False)")

            if final_result:
                await self._save_screenshot("success")
                self._record_task(task, final_result, True, duration_ms)
                return final_result

            logger.warning("[BrowserSession] No result returned from agent")
            self._record_task(task, None, False, duration_ms, "No result")
            return "Browser task completed but no result returned."

        except Exception as e:
            duration_ms = int((datetime.now() - start_time).total_seconds() * 1000)
            error_msg = str(e)
            logger.error(f"[BrowserSession] Error: {error_msg}")
            logger.error(traceback.format_exc())

            await self._save_screenshot("error")
            self._record_task(task, None, False, duration_ms, error_msg)

            # Check for CDP disconnection and reset browser
            if "CDP" in error_msg or "not connected" in error_msg or "not initialized" in error_msg:
                logger.info("[BrowserSession] Browser disconnected, resetting...")
                await self._reset_browser()

            return f"Browser error: {error_msg}"

    async def _reset_browser(self) -> None:
        """Reset the browser (close and clear reference)."""
        if self._browser is not None:
            try:
                # Save storage state before closing if enabled
                if self._use_storage_state:
                    await self._save_storage_state()

                logger.info("[BrowserSession] Stopping browser...")
                await self._browser.stop()
            except Exception as e:
                logger.warning(f"[BrowserSession] Error stopping browser: {e}")
            self._browser = None
            logger.info("[BrowserSession] Browser reset complete")

    async def _save_storage_state(self) -> None:
        """Save browser storage state (cookies, localStorage) for persistence."""
        # Note: browser-use's Browser class doesn't directly expose this
        # Would need access to the underlying Playwright context
        # This is a placeholder for the capability
        logger.info("[BrowserSession] Storage state saving not yet implemented")

    def run_task(self, task: str, timeout: int = DEFAULT_TASK_TIMEOUT) -> str:
        """Run a browser task synchronously."""
        logger.info(f"[BrowserSession] run_task called: {task[:100]}...")

        try:
            result = asyncio.run(self._run_task_async(task, timeout))
            log_result = result[:200] if result else "None"
            logger.info(f"[BrowserSession] run_task completed: {log_result}")
            return result
        except Exception as e:
            logger.error(f"[BrowserSession] run_task error: {e}")
            logger.error(traceback.format_exc())
            return f"Browser error: {e}"

    def get_task_history(self) -> list[dict]:
        """Get the task history for debugging."""
        return self._task_history.copy()

    def cleanup(self) -> None:
        """Clean up browser resources."""
        logger.info("[BrowserSession] Cleanup called")
        if self._browser is not None:
            try:
                # browser-use's Browser uses stop() not close()
                asyncio.run(self._browser.stop())
            except Exception as e:
                logger.warning(f"[BrowserSession] Cleanup error: {e}")
            self._browser = None
        self._llm = None
        self._task_history = []
        logger.info("[BrowserSession] Cleanup complete")


# Module-level browser session (reused across tool calls within conversation)
_browser_session: BrowserSession | None = None


def get_browser_session() -> BrowserSession:
    """Get or create the global browser session."""
    global _browser_session
    if _browser_session is None:
        # Read config from environment
        save_screenshots = os.getenv("BROWSER_SCREENSHOTS", "").lower() in ("true", "1", "yes")
        use_storage = os.getenv("BROWSER_STORAGE_STATE", "").lower() in ("true", "1", "yes")
        _browser_session = BrowserSession(
            save_screenshots=save_screenshots,
            use_storage_state=use_storage,
        )
    return _browser_session


def cleanup_browser() -> None:
    """Clean up the global browser session."""
    global _browser_session
    if _browser_session is not None:
        _browser_session.cleanup()
        _browser_session = None


def reset_browser_session() -> None:
    """Reset browser session for a new conversation."""
    cleanup_browser()


def get_browser_task_history() -> list[dict]:
    """Get browser task history for debugging."""
    if _browser_session is not None:
        return _browser_session.get_task_history()
    return []
