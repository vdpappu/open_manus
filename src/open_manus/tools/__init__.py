"""Tools package: agent tool definitions.

Re-exports all public symbols for backward compatibility.
Mutable state lives in tools._state — access it directly for runtime values.
"""

from langchain_core.tools import BaseTool

from open_manus.tools._state import initialize, shutdown
from open_manus.tools.bash_tool import bash
from open_manus.tools.browser_tool import BrowserSession, browser_use
from open_manus.tools.control import ask_human, terminate
from open_manus.tools.python_tools import file_read, file_write, python_execute

__all__ = [
    "initialize",
    "shutdown",
    "get_tools",
    "BrowserSession",
    "python_execute",
    "file_read",
    "file_write",
    "bash",
    "browser_use",
    "terminate",
    "ask_human",
]


def get_tools() -> list[BaseTool]:
    """Return list of available tools."""
    return [python_execute, file_read, file_write, bash, browser_use, terminate, ask_human]
