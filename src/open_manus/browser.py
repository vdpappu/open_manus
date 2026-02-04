"""Browser automation using browser-use library.

This module provides a wrapper around browser-use for web automation tasks.
"""

import asyncio
import logging
import traceback

import boto3
from browser_use import Agent, Browser
from browser_use.llm.aws.chat_bedrock import ChatAWSBedrock

# Set up logging for debugging
logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)


class BrowserSession:
    """Manages browser-use sessions for web automation.

    Uses AWS Bedrock Claude for LLM-powered browser control.
    Note: Creates a fresh browser for each task to avoid CDP disconnection issues.
    """

    def __init__(self) -> None:
        """Initialize browser session."""
        self._llm: ChatAWSBedrock | None = None
        logger.info("[BrowserSession] Initialized")

    def _get_llm(self) -> ChatAWSBedrock:
        """Get or create the LLM instance (reused across tasks)."""
        if self._llm is None:
            logger.info("[BrowserSession] Creating ChatAWSBedrock LLM...")
            # Create boto3 session to read credentials from ~/.aws/credentials
            session = boto3.Session(region_name="us-west-2")
            self._llm = ChatAWSBedrock(
                model="us.anthropic.claude-sonnet-4-5-20250929-v1:0",
                aws_region="us-west-2",
                session=session,
            )
            logger.info("[BrowserSession] ChatAWSBedrock LLM created")
        return self._llm

    async def _run_task_async(self, task: str) -> str:
        """Run a browser task asynchronously.

        Creates a fresh browser for each task to avoid CDP disconnection issues.

        Args:
            task: Natural language description of the browser task

        Returns:
            Result of the browser task
        """
        logger.info(f"[BrowserSession] _run_task_async called with task: {task[:100]}...")

        # Create a fresh browser for each task
        # browser-use resets/closes the browser after each task, so we can't reuse it
        logger.info("[BrowserSession] Creating fresh Browser for this task...")
        browser = Browser()
        llm = self._get_llm()

        try:
            logger.info("[BrowserSession] Creating Agent...")
            agent = Agent(
                task=task,
                llm=llm,
                browser=browser,
            )

            logger.info("[BrowserSession] Running agent...")
            result = await agent.run()
            logger.info(f"[BrowserSession] Agent completed. Result type: {type(result)}")

            # Extract the final result from the agent history
            if result and hasattr(result, "final_result"):
                final = result.final_result()
                logger.info(f"[BrowserSession] Final result: {str(final)[:200]}...")
                return str(final)
            elif result:
                logger.info(f"[BrowserSession] Result (no final_result): {str(result)[:200]}...")
                return str(result)
            else:
                logger.warning("[BrowserSession] No result returned from agent")
                return "Browser task completed but no result returned."

        except Exception as e:
            logger.error(f"[BrowserSession] Error in _run_task_async: {e}")
            logger.error(traceback.format_exc())
            raise
        finally:
            # Ensure browser is closed
            try:
                await browser.close()
            except Exception:
                pass

    def run_task(self, task: str) -> str:
        """Run a browser task synchronously.

        This is a synchronous wrapper around the async browser-use API.

        Args:
            task: Natural language description of the browser task
                  (e.g., "Go to news.ycombinator.com and get the top post title")

        Returns:
            Result of the browser task
        """
        logger.info(f"[BrowserSession] run_task called with: {task[:100]}...")

        try:
            # Run the async task in a new event loop
            result = asyncio.run(self._run_task_async(task))
            logger.info(f"[BrowserSession] run_task completed: {result[:200] if result else 'None'}...")
            return result
        except Exception as e:
            logger.error(f"[BrowserSession] run_task error: {e}")
            logger.error(traceback.format_exc())
            return f"Browser error: {e}"

    def cleanup(self) -> None:
        """Clean up browser resources.

        Note: Browser is now created fresh for each task and cleaned up after,
        so this method just resets the LLM reference.
        """
        self._llm = None
        logger.info("[BrowserSession] Cleanup complete")


# Module-level browser session (reused across tool calls)
_browser_session: BrowserSession | None = None


def get_browser_session() -> BrowserSession:
    """Get or create the global browser session."""
    global _browser_session
    if _browser_session is None:
        _browser_session = BrowserSession()
    return _browser_session


def cleanup_browser() -> None:
    """Clean up the global browser session."""
    global _browser_session
    if _browser_session is not None:
        _browser_session.cleanup()
        _browser_session = None
