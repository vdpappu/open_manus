"""Tools for the Open Manus agent."""

import sys
from io import StringIO
from typing import Any

from langchain_core.tools import tool


@tool
def python_execute(code: str) -> str:
    """Execute Python code and return the output.

    Args:
        code: Python code to execute

    Returns:
        The stdout output from executing the code, or error message if execution fails
    """
    old_stdout = sys.stdout
    old_stderr = sys.stderr
    redirected_output = StringIO()
    redirected_error = StringIO()

    sys.stdout = redirected_output
    sys.stderr = redirected_error

    # Use same dict for globals and locals so functions can call themselves
    exec_globals: dict[str, Any] = {"__builtins__": __builtins__}

    try:
        exec(code, exec_globals, exec_globals)
        output = redirected_output.getvalue()
        error = redirected_error.getvalue()

        if error:
            return f"STDERR:\n{error}\n\nSTDOUT:\n{output}"
        if output:
            return output.rstrip()
        return "Code executed successfully (no output)"
    except Exception as e:
        return f"Error: {type(e).__name__}: {e}"
    finally:
        sys.stdout = old_stdout
        sys.stderr = old_stderr


def get_tools() -> list:
    """Return list of available tools."""
    return [python_execute]
