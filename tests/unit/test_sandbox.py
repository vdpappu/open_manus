"""Tests for Docker sandbox.

Note: These tests require Docker to be running.
"""

import pytest

from open_manus.sandbox import Sandbox, ExecutionResult, SandboxError


def docker_available() -> bool:
    """Check if Docker is available."""
    try:
        from open_manus.sandbox import _get_docker_client

        client = _get_docker_client()
        client.ping()
        return True
    except Exception:
        return False


# Skip all tests if Docker not available
pytestmark = pytest.mark.skipif(
    not docker_available(), reason="Docker not available"
)


@pytest.mark.unit
class TestSandboxExecution:
    """Tests for Sandbox.execute method."""

    def test_simple_print(self) -> None:
        """Test basic print statement."""
        sandbox = Sandbox()
        result = sandbox.execute("print('hello')")

        assert result.output == "hello"
        assert result.exit_code == 0

    def test_math_calculation(self) -> None:
        """Test math calculation."""
        sandbox = Sandbox()
        result = sandbox.execute("print(2 + 2)")

        assert result.output == "4"
        assert result.exit_code == 0

    def test_multiline_code(self) -> None:
        """Test multiline code execution."""
        sandbox = Sandbox()
        code = """
x = 5
y = 10
print(x + y)
"""
        result = sandbox.execute(code)

        assert result.output == "15"
        assert result.exit_code == 0

    def test_fibonacci(self) -> None:
        """Test Fibonacci calculation."""
        sandbox = Sandbox()
        code = """
def fib(n):
    if n <= 1:
        return n
    return fib(n-1) + fib(n-2)

print(fib(10))
"""
        result = sandbox.execute(code)

        assert result.output == "55"
        assert result.exit_code == 0

    def test_no_output(self) -> None:
        """Test code with no print statement."""
        sandbox = Sandbox()
        result = sandbox.execute("x = 5")

        assert result.output == ""
        assert result.exit_code == 0

    def test_syntax_error(self) -> None:
        """Test handling of syntax errors."""
        sandbox = Sandbox()
        result = sandbox.execute("print('unclosed")

        assert result.exit_code != 0
        assert "SyntaxError" in result.error

    def test_runtime_error(self) -> None:
        """Test handling of runtime errors."""
        sandbox = Sandbox()
        result = sandbox.execute("print(undefined_variable)")

        assert result.exit_code != 0
        assert "NameError" in result.error

    def test_division_by_zero(self) -> None:
        """Test handling of division by zero."""
        sandbox = Sandbox()
        result = sandbox.execute("print(1/0)")

        assert result.exit_code != 0
        assert "ZeroDivisionError" in result.error


@pytest.mark.unit
class TestSandboxIsolation:
    """Tests for container isolation."""

    def test_cannot_see_host_filesystem(self) -> None:
        """Verify container sees its own filesystem, not host."""
        sandbox = Sandbox()
        code = """
import os
# List root directory - should be container's root, not host's
files = os.listdir('/')
print(','.join(sorted(files)[:5]))
"""
        result = sandbox.execute(code)

        # Container should have typical Linux root dirs
        assert result.exit_code == 0
        # Should see container dirs like bin, etc, not host-specific paths
        assert "bin" in result.output or "etc" in result.output

    def test_network_disabled(self) -> None:
        """Verify network access is disabled."""
        sandbox = Sandbox()
        code = """
import socket
try:
    socket.create_connection(('google.com', 80), timeout=2)
    print('CONNECTED')
except Exception as e:
    print(f'BLOCKED: {type(e).__name__}')
"""
        result = sandbox.execute(code)

        assert "BLOCKED" in result.output or result.exit_code != 0


@pytest.mark.unit
class TestSandboxExecuteSafe:
    """Tests for Sandbox.execute_safe convenience method."""

    def test_success_returns_output(self) -> None:
        """Test successful execution returns output."""
        sandbox = Sandbox()
        result = sandbox.execute_safe("print('hello')")

        assert result == "hello"

    def test_no_output_message(self) -> None:
        """Test no output returns appropriate message."""
        sandbox = Sandbox()
        result = sandbox.execute_safe("x = 5")

        assert result == "Code executed successfully (no output)"

    def test_error_returns_error_message(self) -> None:
        """Test error returns error message."""
        sandbox = Sandbox()
        result = sandbox.execute_safe("raise ValueError('test error')")

        assert "Error" in result
        assert "ValueError" in result
