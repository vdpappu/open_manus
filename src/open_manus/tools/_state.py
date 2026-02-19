"""Shared tool state and lifecycle management.

Manages sandbox and browser session instances used by tool functions.
Initialized by AgentContext on entry, cleaned up on exit.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from open_manus.tools.browser_tool import BrowserSession

from open_manus.sandbox import Sandbox

_sandbox: Sandbox | None = None
_browser_session: BrowserSession | None = None


def initialize(sandbox: Sandbox, browser: BrowserSession | None = None) -> None:
    """Initialize tool dependencies. Called by AgentContext on entry."""
    global _sandbox, _browser_session
    _sandbox = sandbox
    _browser_session = browser


def shutdown() -> None:
    """Clean up tool dependencies. Called by AgentContext on exit."""
    global _sandbox, _browser_session
    if _sandbox is not None:
        _sandbox.cleanup()
        _sandbox = None
    if _browser_session is not None:
        _browser_session.cleanup()
        _browser_session = None


def _get_sandbox() -> Sandbox:
    """Get the sandbox instance, raising if not initialized."""
    if _sandbox is None:
        raise RuntimeError("Tools not initialized. Use AgentContext to manage lifecycle.")
    return _sandbox


def _get_browser() -> BrowserSession:
    """Get the browser session, creating lazily if needed."""
    global _browser_session
    if _browser_session is None:
        from open_manus.tools.browser_tool import BrowserSession

        _browser_session = BrowserSession()
    return _browser_session
