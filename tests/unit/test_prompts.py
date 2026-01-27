"""Unit tests for prompts module."""

import pytest
from pathlib import Path

from open_manus.prompts import (
    AGENT_SYSTEM_PROMPT_BASE,
    SCRATCHPAD_PATH,
    get_system_prompt,
)


@pytest.mark.unit
class TestScratchpad:
    """Tests for scratchpad functionality."""

    def test_get_system_prompt_without_scratchpad(self, tmp_path: Path) -> None:
        """Test that get_system_prompt returns base prompt when no scratchpad."""
        # Temporarily change scratchpad path to non-existent location
        import open_manus.prompts as prompts_module

        original_path = prompts_module.SCRATCHPAD_PATH
        prompts_module.SCRATCHPAD_PATH = tmp_path / "nonexistent" / "scratchpad.md"

        try:
            prompt = get_system_prompt()
            assert prompt == AGENT_SYSTEM_PROMPT_BASE
        finally:
            prompts_module.SCRATCHPAD_PATH = original_path

    def test_get_system_prompt_with_scratchpad(self, tmp_path: Path) -> None:
        """Test that get_system_prompt includes scratchpad content."""
        import open_manus.prompts as prompts_module

        original_path = prompts_module.SCRATCHPAD_PATH

        # Create a temporary scratchpad
        scratchpad_path = tmp_path / "scratchpad.md"
        scratchpad_content = """# Scratchpad

## Current Task
Building a test feature

## Plan
- [ ] Step 1
- [x] Step 2
"""
        scratchpad_path.write_text(scratchpad_content)
        prompts_module.SCRATCHPAD_PATH = scratchpad_path

        try:
            prompt = get_system_prompt()
            # Should include base prompt
            assert AGENT_SYSTEM_PROMPT_BASE in prompt
            # Should include scratchpad content
            assert "Building a test feature" in prompt
            assert "Current Scratchpad Contents" in prompt
        finally:
            prompts_module.SCRATCHPAD_PATH = original_path

    def test_get_system_prompt_with_empty_scratchpad(self, tmp_path: Path) -> None:
        """Test that empty scratchpad doesn't add extra content."""
        import open_manus.prompts as prompts_module

        original_path = prompts_module.SCRATCHPAD_PATH

        # Create an empty scratchpad
        scratchpad_path = tmp_path / "scratchpad.md"
        scratchpad_path.write_text("")
        prompts_module.SCRATCHPAD_PATH = scratchpad_path

        try:
            prompt = get_system_prompt()
            # Should just be base prompt (empty scratchpad ignored)
            assert prompt == AGENT_SYSTEM_PROMPT_BASE
        finally:
            prompts_module.SCRATCHPAD_PATH = original_path

    def test_base_prompt_includes_scratchpad_instructions(self) -> None:
        """Test that base prompt includes scratchpad usage instructions."""
        assert "Scratchpad for Complex Tasks" in AGENT_SYSTEM_PROMPT_BASE
        assert "scratchpad.md" in AGENT_SYSTEM_PROMPT_BASE
        assert "file_write" in AGENT_SYSTEM_PROMPT_BASE
