"""Docker sandbox for secure code execution with persistent state."""

import atexit
import base64
import pickle
from pathlib import Path

import docker
from docker.errors import ImageNotFound, APIError, NotFound
from docker.models.containers import Container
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


# Python wrapper script that maintains state via pickle serialization
_WRAPPER_SCRIPT = r'''
import sys
import pickle
import base64

STATE_FILE = "/tmp/python_state.pkl"

def load_state():
    try:
        with open(STATE_FILE, "rb") as f:
            state = pickle.load(f)
            state["__builtins__"] = __builtins__
            return state
    except (FileNotFoundError, EOFError):
        return {"__builtins__": __builtins__}

def save_state(globals_dict):
    to_save = {}
    for key, value in globals_dict.items():
        if key.startswith("_"):
            continue
        try:
            pickle.dumps(value)
            to_save[key] = value
        except Exception:
            pass
    with open(STATE_FILE, "wb") as f:
        pickle.dump(to_save, f)

globals_dict = load_state()
new_code = base64.b64decode(sys.argv[1]).decode("utf-8")

try:
    exec(new_code, globals_dict, globals_dict)
finally:
    save_state(globals_dict)
'''


class Sandbox:
    """Execute Python code in a persistent Docker container.

    The container stays alive across executions, preserving Python state
    (variables, imports, etc.) within a session via pickle serialization.
    """

    IMAGE = "python:3.11-slim"
    MEMORY_LIMIT = "512m"

    def __init__(self, timeout: int = 30) -> None:
        """Initialize sandbox.

        Args:
            timeout: Max execution time in seconds
        """
        self.timeout = timeout
        self._client: docker.DockerClient | None = None
        self._container: Container | None = None
        self._wrapper_installed: bool = False

        # Register cleanup on exit
        atexit.register(self.cleanup)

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

    def _ensure_container(self) -> Container:
        """Ensure a running container exists, creating one if needed."""
        if self._container is not None:
            try:
                self._container.reload()
                if self._container.status == "running":
                    return self._container
            except NotFound:
                self._container = None
                self._wrapper_installed = False

        self._ensure_image()

        # Start container with sleep to keep it alive
        self._container = self.client.containers.run(
            self.IMAGE,
            command=["sleep", "infinity"],
            detach=True,
            mem_limit=self.MEMORY_LIMIT,
            network_disabled=True,
            stdin_open=True,
            tty=True,
        )

        self._wrapper_installed = False
        return self._container

    def _ensure_wrapper(self, container: Container) -> None:
        """Install the wrapper script in the container."""
        if self._wrapper_installed:
            return

        # Write wrapper script to container using base64 to avoid escaping issues
        encoded_script = base64.b64encode(_WRAPPER_SCRIPT.encode("utf-8")).decode("ascii")
        result = container.exec_run(
            cmd=["sh", "-c", f"echo {encoded_script} | base64 -d > /tmp/wrapper.py"],
            stdout=True,
            stderr=True,
        )

        if result.exit_code != 0:
            raise SandboxError(f"Failed to install wrapper script: {result.output}")

        self._wrapper_installed = True

    def execute(self, code: str) -> ExecutionResult:
        """Execute Python code in the persistent container.

        Variables and imports persist across calls within the same session.

        Args:
            code: Python code to execute

        Returns:
            ExecutionResult with output, error, and exit code

        Raises:
            SandboxError: If execution fails due to Docker issues
        """
        try:
            container = self._ensure_container()
            self._ensure_wrapper(container)

            # Base64 encode the code to avoid shell escaping issues
            encoded_code = base64.b64encode(code.encode("utf-8")).decode("ascii")

            result = container.exec_run(
                cmd=["python", "/tmp/wrapper.py", encoded_code],
                stdout=True,
                stderr=True,
                demux=True,
            )

            stdout_bytes, stderr_bytes = result.output
            stdout = (stdout_bytes or b"").decode("utf-8").rstrip()
            stderr = (stderr_bytes or b"").decode("utf-8").rstrip()

            return ExecutionResult(
                output=stdout,
                error=stderr,
                exit_code=result.exit_code,
            )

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

    def reset(self) -> None:
        """Reset the sandbox by destroying and recreating the container.

        This clears all Python state (variables, imports, etc.).
        """
        self.cleanup()
        # Container will be recreated on next execute()

    def cleanup(self) -> None:
        """Clean up the container."""
        if self._container is not None:
            try:
                self._container.remove(force=True)
            except Exception:
                pass  # Container might already be gone
            self._container = None
            self._wrapper_installed = False
