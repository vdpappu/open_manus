"""Docker sandbox for secure code execution."""

import os
from pathlib import Path

import docker
from docker.errors import ContainerError, ImageNotFound, APIError
from dataclasses import dataclass


def _get_docker_client() -> docker.DockerClient:
    """Get Docker client, handling Mac Docker Desktop socket location."""
    # Try default first (works on Linux and some Mac setups)
    try:
        client = docker.from_env()
        client.ping()
        return client
    except docker.errors.DockerException:
        pass

    # Mac Docker Desktop often uses ~/.docker/run/docker.sock
    mac_socket = Path.home() / ".docker" / "run" / "docker.sock"
    if mac_socket.exists():
        return docker.DockerClient(base_url=f"unix://{mac_socket}")

    # Give up with helpful error
    raise docker.errors.DockerException(
        "Cannot connect to Docker. Ensure Docker Desktop is running. "
        "On Mac, check that ~/.docker/run/docker.sock exists."
    )


@dataclass
class ExecutionResult:
    """Result of code execution."""

    output: str
    error: str
    exit_code: int


class SandboxError(Exception):
    """Error during sandbox execution."""

    pass


class Sandbox:
    """Execute Python code in a Docker container."""

    IMAGE = "python:3.11-slim"
    MEMORY_LIMIT = "512m"

    def __init__(self, timeout: int = 30) -> None:
        """Initialize sandbox.

        Args:
            timeout: Max execution time in seconds
        """
        self.timeout = timeout
        self._client: docker.DockerClient | None = None

    @property
    def client(self) -> docker.DockerClient:
        """Lazy initialization of Docker client."""
        if self._client is None:
            self._client = _get_docker_client()
        return self._client

    def _ensure_image(self) -> None:
        """Pull the Python image if not available."""
        try:
            self.client.images.get(self.IMAGE)
        except ImageNotFound:
            self.client.images.pull(self.IMAGE)

    def execute(self, code: str) -> ExecutionResult:
        """Execute Python code in container.

        Args:
            code: Python code to execute

        Returns:
            ExecutionResult with output, error, and exit code

        Raises:
            SandboxError: If execution fails due to Docker issues
        """
        self._ensure_image()

        # Escape code for shell - wrap in python -c
        # Using heredoc approach for multiline code
        escaped_code = code.replace("'", "'\"'\"'")
        command = f"python -c '{escaped_code}'"

        try:
            container = self.client.containers.run(
                self.IMAGE,
                command=["sh", "-c", command],
                detach=True,
                mem_limit=self.MEMORY_LIMIT,
                network_disabled=True,
                stdout=True,
                stderr=True,
            )

            try:
                result = container.wait(timeout=self.timeout)
                exit_code = result.get("StatusCode", -1)

                stdout = container.logs(stdout=True, stderr=False).decode("utf-8")
                stderr = container.logs(stdout=False, stderr=True).decode("utf-8")

                return ExecutionResult(
                    output=stdout.rstrip(),
                    error=stderr.rstrip(),
                    exit_code=exit_code,
                )
            finally:
                container.remove(force=True)

        except ContainerError as e:
            raise SandboxError(f"Container execution failed: {e}") from e
        except APIError as e:
            raise SandboxError(f"Docker API error: {e}") from e
        except Exception as e:
            raise SandboxError(f"Unexpected error: {e}") from e

    def execute_safe(self, code: str) -> str:
        """Execute code and return formatted output string.

        Convenience method that handles errors and formats output
        suitable for returning to the LLM.

        Args:
            code: Python code to execute

        Returns:
            Formatted string with output or error message
        """
        try:
            result = self.execute(code)

            if result.exit_code != 0:
                if result.error:
                    return f"Error:\n{result.error}"
                return f"Error: Process exited with code {result.exit_code}"

            if result.error and result.output:
                return f"STDERR:\n{result.error}\n\nSTDOUT:\n{result.output}"

            if result.output:
                return result.output

            return "Code executed successfully (no output)"

        except SandboxError as e:
            return f"Sandbox Error: {e}"
