"""Tools for the Open Manus agent."""

from langchain_core.tools import tool

from open_manus.sandbox import Sandbox

# Module-level sandbox instance (fresh container per execution for now)
_sandbox = Sandbox(timeout=30)


@tool
def python_execute(code: str) -> str:
    """Execute Python code in a secure Docker container and return the output.

    Args:
        code: Python code to execute

    Returns:
        The stdout output from executing the code, or error message if execution fails
    """
    return _sandbox.execute_safe(code)


def get_tools() -> list:
    """Return list of available tools."""
    return [python_execute]
