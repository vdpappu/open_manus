"""Unit tests for tools."""

import pytest

from open_manus.tools import python_execute, get_tools, reset_sandbox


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

    def test_contains_python_execute(self) -> None:
        """Test that python_execute is in the tools list."""
        tools = get_tools()
        tool_names = [t.name for t in tools]
        assert "python_execute" in tool_names
