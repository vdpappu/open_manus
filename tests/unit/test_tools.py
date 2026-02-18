"""Unit tests for tools."""


import pytest

from open_manus.tools import (
    _sandbox,
    bash,
    file_read,
    file_write,
    get_tools,
    python_execute,
    reset_sandbox,
    terminate,
)


def docker_available() -> bool:
    """Check if Docker is available."""
    try:
        from open_manus.sandbox import _get_docker_client

        client = _get_docker_client()
        client.ping()
        return True
    except Exception:
        return False


@pytest.fixture(autouse=True)
def reset_sandbox_between_tests() -> None:
    """Reset sandbox before each test to ensure clean state."""
    if docker_available():
        reset_sandbox()


@pytest.mark.unit
@pytest.mark.skipif(not docker_available(), reason="Docker not available")
class TestPythonExecute:
    """Tests for python_execute tool."""

    def test_simple_print(self) -> None:
        """Test basic print statement."""
        result = python_execute.invoke({"code": "print('hello')"})
        assert result == "hello"

    def test_math_calculation(self) -> None:
        """Test math calculation with print."""
        result = python_execute.invoke({"code": "print(2 + 2)"})
        assert result == "4"

    def test_multiline_code(self) -> None:
        """Test multiline code execution."""
        code = """
x = 5
y = 10
print(x + y)
"""
        result = python_execute.invoke({"code": code})
        assert result == "15"

    def test_fibonacci(self) -> None:
        """Test Fibonacci calculation - the milestone test."""
        code = """
def fib(n):
    if n <= 1:
        return n
    return fib(n-1) + fib(n-2)

print(fib(10))
"""
        result = python_execute.invoke({"code": code})
        assert result == "55"

    def test_no_output(self) -> None:
        """Test code with no print statement."""
        result = python_execute.invoke({"code": "x = 5"})
        assert result == "Code executed successfully (no output)"

    def test_syntax_error(self) -> None:
        """Test handling of syntax errors."""
        result = python_execute.invoke({"code": "print('unclosed"})
        assert "Error:" in result
        assert "SyntaxError" in result

    def test_runtime_error(self) -> None:
        """Test handling of runtime errors."""
        result = python_execute.invoke({"code": "print(undefined_variable)"})
        assert "Error:" in result
        assert "NameError" in result

    def test_division_by_zero(self) -> None:
        """Test handling of division by zero."""
        result = python_execute.invoke({"code": "print(1/0)"})
        assert "Error:" in result
        assert "ZeroDivisionError" in result


@pytest.mark.unit
class TestGetTools:
    """Tests for get_tools function."""

    def test_returns_list(self) -> None:
        """Test that get_tools returns a list."""
        tools = get_tools()
        assert isinstance(tools, list)

    def test_contains_all_tools(self) -> None:
        """Test that all tools are in the tools list."""
        tools = get_tools()
        tool_names = [t.name for t in tools]
        assert "python_execute" in tool_names
        assert "file_read" in tool_names
        assert "file_write" in tool_names
        assert "bash" in tool_names
        assert "browser_use" in tool_names
        assert "terminate" in tool_names
        assert "ask_human" in tool_names


@pytest.mark.unit
@pytest.mark.skipif(not docker_available(), reason="Docker not available")
class TestFileTools:
    """Tests for file_read and file_write tools."""

    def test_file_write_and_read(self) -> None:
        """Test writing and reading a file."""
        # Write a file
        result = file_write.invoke({"path": "test_file.txt", "content": "Hello, World!"})
        assert "Successfully wrote" in result

        # Read the file
        result = file_read.invoke({"path": "test_file.txt"})
        assert result == "Hello, World!"

        # Clean up
        workspace = _sandbox.workspace_path
        (workspace / "test_file.txt").unlink()

    def test_file_read_nonexistent(self) -> None:
        """Test reading a file that doesn't exist."""
        result = file_read.invoke({"path": "nonexistent_file.txt"})
        assert "Error" in result
        assert "does not exist" in result

    def test_file_write_creates_directories(self) -> None:
        """Test that file_write creates parent directories."""
        result = file_write.invoke({
            "path": "subdir/nested/test.txt",
            "content": "nested content"
        })
        assert "Successfully wrote" in result

        # Verify file exists
        workspace = _sandbox.workspace_path
        assert (workspace / "subdir" / "nested" / "test.txt").exists()

        # Clean up
        import shutil
        shutil.rmtree(workspace / "subdir")

    def test_file_path_escape_blocked(self) -> None:
        """Test that paths escaping workspace are blocked."""
        result = file_write.invoke({"path": "../escape.txt", "content": "bad"})
        assert "Error" in result
        assert "escapes workspace" in result

    def test_file_read_directory_error(self) -> None:
        """Test that reading a directory returns an error."""
        # Create a directory
        workspace = _sandbox.workspace_path
        (workspace / "testdir").mkdir(exist_ok=True)

        result = file_read.invoke({"path": "testdir"})
        assert "Error" in result
        assert "directory" in result

        # Clean up
        (workspace / "testdir").rmdir()


@pytest.mark.unit
@pytest.mark.skipif(not docker_available(), reason="Docker not available")
class TestBashTool:
    """Tests for bash tool."""

    def test_bash_ls(self) -> None:
        """Test listing files with ls."""
        # Create a test file first
        file_write.invoke({"path": "bash_test.txt", "content": "test"})

        result = bash.invoke({"command": "ls"})
        assert "bash_test.txt" in result

        # Clean up
        workspace = _sandbox.workspace_path
        (workspace / "bash_test.txt").unlink()

    def test_bash_echo(self) -> None:
        """Test echo command."""
        result = bash.invoke({"command": "echo 'Hello from bash'"})
        assert "Hello from bash" in result

    def test_bash_python_script(self) -> None:
        """Test running a Python script via bash."""
        # Create a Python script
        file_write.invoke({
            "path": "hello.py",
            "content": "print('Hello from Python!')"
        })

        result = bash.invoke({"command": "python hello.py"})
        assert "Hello from Python!" in result

        # Clean up
        workspace = _sandbox.workspace_path
        (workspace / "hello.py").unlink()

    def test_bash_python_script_with_args(self) -> None:
        """Test running a Python script with arguments."""
        script = """
import sys
n = int(sys.argv[1]) if len(sys.argv) > 1 else 0
print(n * 2)
"""
        file_write.invoke({"path": "double.py", "content": script})

        result = bash.invoke({"command": "python double.py 21"})
        assert "42" in result

        # Clean up
        workspace = _sandbox.workspace_path
        (workspace / "double.py").unlink()

    def test_bash_error_command(self) -> None:
        """Test that bash returns error for failing commands."""
        result = bash.invoke({"command": "exit 1"})
        assert "Error" in result

    def test_bash_working_directory(self) -> None:
        """Test that bash runs in /workspace."""
        result = bash.invoke({"command": "pwd"})
        assert "/workspace" in result


@pytest.mark.unit
class TestControlTools:
    """Tests for terminate and ask_human control tools."""

    def test_terminate_returns_marker(self) -> None:
        """Test that terminate returns the completion marker."""
        result = terminate.invoke({"message": "Task done"})
        assert "[TASK COMPLETE]" in result
        assert "Task done" in result

    def test_terminate_with_detailed_message(self) -> None:
        """Test terminate with a detailed completion message."""
        result = terminate.invoke({
            "message": "Created fib.py with fibonacci function. fib(10) = 55"
        })
        assert "[TASK COMPLETE]" in result
        assert "fib.py" in result
        assert "55" in result

    def test_ask_human_in_tools_list(self) -> None:
        """Test that ask_human is included in tools list.

        Note: ask_human uses interrupt() which requires graph context,
        so it can only be fully tested via integration tests.
        """
        tools = get_tools()
        tool_names = [t.name for t in tools]
        assert "ask_human" in tool_names


@pytest.mark.unit
class TestBrowserTool:
    """Tests for browser_use tool."""

    def test_browser_use_in_tools_list(self) -> None:
        """Test that browser_use is included in tools list."""
        tools = get_tools()
        tool_names = [t.name for t in tools]
        assert "browser_use" in tool_names

    def test_browser_use_has_correct_description(self) -> None:
        """Test that browser_use tool has appropriate description."""
        tools = get_tools()
        browser_tool = next(t for t in tools if t.name == "browser_use")
        # Check description mentions key capabilities
        assert "browser" in browser_tool.description.lower()
        assert "web" in browser_tool.description.lower()

    def test_browser_use_has_task_parameter(self) -> None:
        """Test that browser_use tool accepts a task parameter."""
        tools = get_tools()
        browser_tool = next(t for t in tools if t.name == "browser_use")
        # Check the tool has the expected input schema
        schema = browser_tool.args_schema.schema()
        assert "task" in schema.get("properties", {})
        assert schema["properties"]["task"]["type"] == "string"
