"""Bash command execution tool."""

from langchain_core.tools import tool

from open_manus.tools._state import _get_sandbox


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
    sandbox = _get_sandbox()
    try:
        result = sandbox.run_bash(command)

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
