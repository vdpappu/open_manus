"""Integration tests for browser_use tool.

These tests require:
- Chromium browser installed (playwright install chromium)
- AWS credentials configured
- Network access

Run with: uv run pytest tests/integration/test_browser.py -v
"""

import pytest

from open_manus.tools import browser_use


@pytest.mark.integration
@pytest.mark.slow
class TestBrowserIntegration:
    """Integration tests for browser_use tool with real browser."""

    def test_navigate_to_example_com(self) -> None:
        """Test basic navigation to example.com."""
        result = browser_use.invoke({
            "task": "Go to example.com and return the page title"
        })
        # example.com should return something about "Example Domain"
        assert result is not None
        assert "example" in result.lower()

    def test_extract_content_from_page(self) -> None:
        """Test extracting content from a simple page."""
        result = browser_use.invoke({
            "task": "Go to example.com and tell me what the main heading says"
        })
        assert result is not None
        # example.com has "Example Domain" as the main heading
        assert "example domain" in result.lower()

    def test_hacker_news_top_post(self) -> None:
        """Test getting top post from Hacker News - the milestone test."""
        result = browser_use.invoke({
            "task": "Go to news.ycombinator.com and get the title of the top post"
        })
        assert result is not None
        # Should return some title (we can't predict what it will be)
        assert len(result) > 20  # Should have meaningful content
        # Should not be an error message
        assert "error" not in result.lower() or "browser error" not in result.lower()
