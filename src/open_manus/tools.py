"""Tools for the Open Manus agent."""

from langchain_core.tools import tool
from langgraph.types import interrupt

from open_manus.browser import cleanup_browser, get_browser_session, reset_browser_session
from open_manus.sandbox import Sandbox

# Module-level sandbox instance with persistent state across executions
# Uses default config values (timeout, workspace_path, etc.)
_sandbox = Sandbox()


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
    return _sandbox.execute_safe(code)


@tool
def file_read(path: str) -> str:
    """Read the contents of a file in the workspace.

    Args:
        path: Path to the file, relative to /workspace (e.g., "fib.py" or "src/main.py")

    Returns:
        The contents of the file, or an error message if the file doesn't exist
    """
    try:
        resolved_path = _sandbox.validate_workspace_path(path)
        if not resolved_path.exists():
            return f"Error: File '{path}' does not exist"
        if resolved_path.is_dir():
            return f"Error: '{path}' is a directory, not a file"
        return resolved_path.read_text()
    except ValueError as e:
        return f"Error: {e}"
    except Exception as e:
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
    try:
        resolved_path = _sandbox.validate_workspace_path(path)
        resolved_path.parent.mkdir(parents=True, exist_ok=True)
        resolved_path.write_text(content)
        return f"Successfully wrote to '{path}'"
    except ValueError as e:
        return f"Error: {e}"
    except Exception as e:
        return f"Error writing file: {e}"


@tool
def terminate(message: str) -> str:
    """Signal that the task is complete and provide a final message to the user.

    Use this tool when you have successfully completed the user's request.
    Do NOT use this for errors or when you need more information - use ask_human instead.

    Args:
        message: A brief summary of what was accomplished

    Returns:
        The completion message (will be displayed to user and end the conversation turn)
    """
    return f"[TASK COMPLETE] {message}"


@tool
def ask_human(question: str) -> str:
    """Ask the user for clarification or additional information.

    Use this tool when:
    - The request is ambiguous and you need clarification
    - You need information that wasn't provided (file paths, preferences, etc.)
    - You've tried multiple approaches and are stuck
    - You're about to do something destructive and want confirmation

    Do NOT use this for:
    - Reporting errors (just state the error in your response)
    - Asking permission for routine operations

    Args:
        question: The question to ask the user

    Returns:
        The user's response
    """
    # interrupt() pauses graph execution and returns control to the caller
    # The caller (main.py) gets the question, prompts user, and resumes with response
    response = interrupt(question)
    return response


@tool
def bash(command: str) -> str:
    """Execute a shell command in the workspace directory.

    Commands run inside the Docker container with /workspace as the working directory.
    Use this for running scripts, listing files, or other shell operations.

    Args:
        command: Shell command to execute (e.g., "ls -la", "python fib.py 10")

    Returns:
        The command output (stdout and stderr combined), or error message
    """
    try:
        result = _sandbox.run_bash(command)

        if result.exit_code != 0:
            if result.error:
                return f"Error (exit code {result.exit_code}):\n{result.error}"
            return f"Error: Command exited with code {result.exit_code}"

        if result.error and result.output:
            return f"STDERR:\n{result.error}\n\nSTDOUT:\n{result.output}"

        if result.output:
            return result.output

        return "Command executed successfully (no output)"

    except Exception as e:
        return f"Error executing command: {e}"


@tool
def browser_use(task: str) -> str:
    """Complete a browser task using AI-powered web automation.

    Use this tool for ANY web-related tasks:
    - Navigating to websites
    - Reading web content
    - Searching the web
    - Extracting information from pages
    - Interacting with web forms (clicking, typing)

    The browser agent will autonomously:
    - Navigate to the appropriate website
    - Find and extract the requested information
    - Handle popups, cookie banners, etc.
    - Return the result

    Args:
        task: Natural language description of what to do
              Examples:
              - "Go to news.ycombinator.com and get the title of the top post"
              - "Search Google for 'Python tutorials' and list the first 5 results"
              - "Go to weather.com and find the temperature in San Francisco"

    Returns:
        The result of the browser task, or an error message if it fails
    """
    import logging

    logger = logging.getLogger(__name__)
    logger.info(f"[browser_use tool] Called with task: {task[:100]}...")

    try:
        session = get_browser_session()
        logger.info("[browser_use tool] Got session, calling run_task...")
        result = session.run_task(task)
        logger.info(f"[browser_use tool] Result: {result[:200] if result else 'None'}...")
        return result
    except Exception as e:
        logger.error(f"[browser_use tool] Error: {e}")
        import traceback

        logger.error(traceback.format_exc())
        return f"Browser error: {e}"


def get_tools() -> list:
    """Return list of available tools."""
    return [python_execute, file_read, file_write, bash, browser_use, terminate, ask_human]


def reset_sandbox() -> None:
    """Reset the sandbox, clearing all Python state."""
    _sandbox.reset()


def cleanup_sandbox() -> None:
    """Clean up the sandbox container and browser."""
    _sandbox.cleanup()
    cleanup_browser()


# Re-export browser session reset for use in main.py
__all__ = ["get_tools", "reset_sandbox", "cleanup_sandbox", "reset_browser_session"]
