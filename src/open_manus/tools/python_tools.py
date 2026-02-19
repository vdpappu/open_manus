"""Python execution and file operation tools."""

from langchain_core.tools import tool

from open_manus.tools._state import _get_sandbox


@tool
def python_execute(code: str) -> str:
    """Execute Python code in a secure Docker container and return the output.

    Variables persist across calls within the same session.
    Note: Imports and functions do NOT persist - redefine them each time.

    The working directory is /workspace, which is shared with the host.

    Args:
        code: Python code to execute

    Returns:
        The stdout output from executing the code, or error message if execution fails
    """
    return _get_sandbox().execute_safe(code)


@tool
def file_read(path: str) -> str:
    """Read the contents of a file in the workspace.

    Args:
        path: Path to the file, relative to /workspace (e.g., "fib.py" or "src/main.py")

    Returns:
        The contents of the file, or an error message if the file doesn't exist
    """
    sandbox = _get_sandbox()
    try:
        resolved_path = sandbox.validate_workspace_path(path)
        if not resolved_path.exists():
            return f"Error: File '{path}' does not exist"
        if resolved_path.is_dir():
            return f"Error: '{path}' is a directory, not a file"
        return resolved_path.read_text()
    except ValueError as e:
        return f"Error: {e}"
    except OSError as e:
        return f"Error reading file: {e}"


@tool
def file_write(path: str, content: str) -> str:
    """Write content to a file in the workspace.

    Creates parent directories if they don't exist.
    Overwrites the file if it already exists.

    Args:
        path: Path to the file, relative to /workspace (e.g., "fib.py" or "src/main.py")
        content: Content to write to the file

    Returns:
        Success message or error message
    """
    sandbox = _get_sandbox()
    try:
        resolved_path = sandbox.validate_workspace_path(path)
        resolved_path.parent.mkdir(parents=True, exist_ok=True)
        resolved_path.write_text(content)
        return f"Successfully wrote to '{path}'"
    except ValueError as e:
        return f"Error: {e}"
    except OSError as e:
        return f"Error writing file: {e}"
