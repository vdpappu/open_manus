"""Agent context for dependency management.

Manages lifecycle of sandbox, browser, and checkpointer instances.
Replaces module-level singletons with dependency injection pattern.
"""

from types import TracebackType

from langgraph.checkpoint.sqlite import SqliteSaver

from open_manus.browser import BrowserSession
from open_manus.core.config import get_settings
from open_manus.sandbox import Sandbox


class AgentContext:
    """Manages agent dependencies and their lifecycle.

    Use as a context manager to ensure proper cleanup:

        with AgentContext() as ctx:
            tools = create_tools(ctx.sandbox, ctx.browser)
            agent = create_agent(ctx.checkpointer)
    """

    def __init__(self) -> None:
        """Initialize agent context with config defaults."""
        self.config = get_settings()

        # Lazy initialization - create on first access
        self._sandbox: Sandbox | None = None
        self._browser: BrowserSession | None = None
        self._checkpointer: SqliteSaver | None = None

    @property
    def sandbox(self) -> Sandbox:
        """Get or create the sandbox instance."""
        if self._sandbox is None:
            self._sandbox = Sandbox()
        return self._sandbox

    @property
    def browser(self) -> BrowserSession:
        """Get or create the browser session instance."""
        if self._browser is None:
            self._browser = BrowserSession()
        return self._browser

    @property
    def checkpointer(self) -> SqliteSaver:
        """Get or create the checkpointer instance."""
        if self._checkpointer is None:
            import sqlite3

            self.config.workspace_path.mkdir(parents=True, exist_ok=True)
            conn = sqlite3.connect(str(self.config.checkpoint_db_path), check_same_thread=False)
            self._checkpointer = SqliteSaver(conn)
        return self._checkpointer

    def cleanup(self) -> None:
        """Clean up all resources."""
        if self._sandbox is not None:
            self._sandbox.cleanup()
            self._sandbox = None

        if self._browser is not None:
            self._browser.cleanup()
            self._browser = None

        # Checkpointer cleanup handled by SQLite connection
        self._checkpointer = None

    def __enter__(self) -> "AgentContext":
        """Context manager entry."""
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        """Context manager exit with cleanup."""
        self.cleanup()
