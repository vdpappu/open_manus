"""Unit tests for configuration module."""

import os
from pathlib import Path

import pytest

from open_manus.core.config import Settings, get_settings


@pytest.mark.unit
class TestSettings:
    """Tests for Settings class."""

    def test_default_values(self) -> None:
        """Test that default values are set correctly."""
        settings = Settings()
        assert settings.aws_region == "us-west-2"
        assert settings.model_id == "us.anthropic.claude-sonnet-4-5-20250929-v1:0"
        assert settings.sandbox_timeout == 30
        assert settings.browser_task_timeout == 120

    def test_env_var_override(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """Test that environment variables override defaults."""
        monkeypatch.setenv("OPEN_MANUS_AWS_REGION", "us-east-1")
        monkeypatch.setenv("OPEN_MANUS_SANDBOX_TIMEOUT", "60")

        settings = Settings()
        assert settings.aws_region == "us-east-1"
        assert settings.sandbox_timeout == 60

    def test_computed_paths(self) -> None:
        """Test that computed path properties work correctly."""
        settings = Settings()

        assert settings.checkpoint_db_path == settings.workspace_path / ".checkpoints.db"
        assert settings.thread_id_file == settings.workspace_path / ".thread_id"
        assert settings.scratchpad_path == settings.workspace_path / "scratchpad.md"
        assert settings.screenshots_dir == settings.workspace_path / "screenshots"
        assert settings.storage_state_file == settings.workspace_path / ".browser_storage.json"

    def test_custom_workspace_path(self, tmp_path: Path) -> None:
        """Test using custom workspace path."""
        settings = Settings(workspace_path=tmp_path)
        assert settings.workspace_path == tmp_path
        assert settings.checkpoint_db_path == tmp_path / ".checkpoints.db"


@pytest.mark.unit
class TestGetSettings:
    """Tests for get_settings singleton."""

    def test_returns_same_instance(self) -> None:
        """Test that get_settings returns the same instance."""
        # Note: This test may be affected by other tests
        # In a real scenario, we'd need to reset the global state
        settings1 = get_settings()
        settings2 = get_settings()
        assert settings1 is settings2
