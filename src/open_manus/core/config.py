"""Configuration management using Pydantic Settings.

All configuration values should be defined here with sensible defaults.
Values can be overridden via environment variables with OPEN_MANUS_ prefix.
"""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings with environment variable support.

    Environment variables should use OPEN_MANUS_ prefix.
    Example: OPEN_MANUS_AWS_REGION=us-east-1
    """

    model_config = SettingsConfigDict(
        env_prefix="OPEN_MANUS_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # ==================== LLM Configuration ====================
    aws_region: str = "us-west-2"
    model_id: str = "us.anthropic.claude-sonnet-4-5-20250929-v1:0"

    # ==================== Sandbox Configuration ====================
    sandbox_image: str = "python:3.11-slim"
    sandbox_memory_limit: str = "512m"
    sandbox_timeout: int = 30

    # ==================== Browser Configuration ====================
    browser_headless: bool = False
    browser_screenshots: bool = False
    browser_storage_state: bool = False
    browser_task_timeout: int = 120

    # ==================== Paths ====================
    workspace_path: Path = Path.cwd() / "workspace"

    @property
    def checkpoint_db_path(self) -> Path:
        """Path to SQLite checkpoint database."""
        return self.workspace_path / ".checkpoints.db"

    @property
    def thread_id_file(self) -> Path:
        """Path to thread ID persistence file."""
        return self.workspace_path / ".thread_id"

    @property
    def scratchpad_path(self) -> Path:
        """Path to agent scratchpad file."""
        return self.workspace_path / "scratchpad.md"

    @property
    def screenshots_dir(self) -> Path:
        """Directory for browser screenshots."""
        return self.workspace_path / "screenshots"

    @property
    def storage_state_file(self) -> Path:
        """Path to browser storage state file."""
        return self.workspace_path / ".browser_storage.json"


# Global settings instance
_settings: Settings | None = None


def get_settings() -> Settings:
    """Get the global settings instance (singleton pattern).

    Creates the instance on first call, subsequent calls return the same instance.
    """
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings
