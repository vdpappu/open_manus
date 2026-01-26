"""Tools for the Open Manus agent."""

from langchain_core.tools import tool

from open_manus.sandbox import Sandbox

# Module-level sandbox instance with persistent state across executions
_sandbox = Sandbox(timeout=30)


@tool
def python_execute(code: str) -> str:
    """Execute Python code in a secure Docker container and return the output.

    Variables and imports persist across calls within the same session.

    Args:
        code: Python code to execute

    Returns:
        The stdout output from executing the code, or error message if execution fails
    """
    return _sandbox.execute_safe(code)


def get_tools() -> list:
    """Return list of available tools."""
    return [python_execute]


def reset_sandbox() -> None:
    """Reset the sandbox, clearing all Python state."""
    _sandbox.reset()


def cleanup_sandbox() -> None:
    """Clean up the sandbox container."""
    _sandbox.cleanup()
