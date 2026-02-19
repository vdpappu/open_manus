"""Agent context for dependency management.

Manages lifecycle of sandbox, browser, and checkpointer instances.
Replaces module-level singletons with dependency injection pattern.

Usage:
    with AgentContext() as ctx:
        agent = create_agent(ctx.checkpointer)
        # tools are automatically initialized
"""

import sqlite3
from types import TracebackType

from langgraph.checkpoint.sqlite import SqliteSaver

from open_manus.core.config import get_settings
from open_manus.sandbox import Sandbox
from open_manus.tools.browser_tool import BrowserSession


class AgentContext:
    """Manages agent dependencies and their lifecycle.

    On enter: creates sandbox, browser, checkpointer and initializes tools.
    On exit: cleans up all resources.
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
            self.config.workspace_path.mkdir(parents=True, exist_ok=True)
            conn = sqlite3.connect(str(self.config.checkpoint_db_path), check_same_thread=False)
            self._checkpointer = SqliteSaver(conn)
        return self._checkpointer

    def initialize_tools(self) -> None:
        """Wire sandbox and browser into the tools module."""
        from open_manus.tools._state import initialize

        initialize(self.sandbox, self.browser)

    def reset_sandbox(self) -> None:
        """Reset the sandbox, clearing all Python state."""
        self.sandbox.reset()

    def reset_browser(self) -> None:
        """Reset the browser session for a new conversation."""
        if self._browser is not None:
            self._browser.cleanup()
            self._browser = None
        from open_manus.tools import _state

        _state._browser_session = None

    def cleanup(self) -> None:
        """Clean up all resources."""
        from open_manus.tools._state import shutdown

        shutdown()

        # Clear our references (tools.shutdown already cleaned up the instances)
        self._sandbox = None
        self._browser = None
        self._checkpointer = None

    def __enter__(self) -> "AgentContext":
        """Context manager entry - initializes tools."""
        self.initialize_tools()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        """Context manager exit with cleanup."""
        self.cleanup()
