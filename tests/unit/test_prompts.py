"""Unit tests for system prompts."""

from pathlib import Path

import pytest

from open_manus.core.config import get_settings
from open_manus.prompts import AGENT_SYSTEM_PROMPT_BASE, get_system_prompt


@pytest.mark.unit
class TestScratchpad:
    """Tests for scratchpad functionality."""

    def test_get_system_prompt_without_scratchpad(self) -> None:
        """Test prompt when scratchpad doesn't exist."""
        config = get_settings()
        # Ensure scratchpad doesn't exist
        if config.scratchpad_path.exists():
            config.scratchpad_path.unlink()

        prompt = get_system_prompt()
        assert prompt == AGENT_SYSTEM_PROMPT_BASE
        assert "Current Scratchpad Contents" not in prompt

    def test_get_system_prompt_with_scratchpad(self) -> None:
        """Test prompt includes scratchpad content when it exists."""
        config = get_settings()
        # Create a scratchpad file
        config.scratchpad_path.parent.mkdir(parents=True, exist_ok=True)
        config.scratchpad_path.write_text("# Test Scratchpad\n\n## Current Task\nTesting\n")

        prompt = get_system_prompt()

        assert "Current Scratchpad Contents" in prompt
        assert "Test Scratchpad" in prompt
        assert "Testing" in prompt

        # Cleanup
        config.scratchpad_path.unlink()

    def test_get_system_prompt_with_empty_scratchpad(self) -> None:
        """Test prompt when scratchpad exists but is empty."""
        config = get_settings()
        config.scratchpad_path.parent.mkdir(parents=True, exist_ok=True)
        config.scratchpad_path.write_text("")

        prompt = get_system_prompt()

        # Empty scratchpad should not be included
        assert prompt == AGENT_SYSTEM_PROMPT_BASE
        assert "Current Scratchpad Contents" not in prompt

        # Cleanup
        config.scratchpad_path.unlink()

    def test_base_prompt_includes_scratchpad_instructions(self) -> None:
        """Test that base prompt includes scratchpad usage instructions."""
        assert "scratchpad" in AGENT_SYSTEM_PROMPT_BASE.lower()
        assert "/workspace/scratchpad.md" in AGENT_SYSTEM_PROMPT_BASE
