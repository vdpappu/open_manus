"""Pytest configuration and fixtures."""

import pytest


def pytest_configure(config: pytest.Config) -> None:
    """Register custom markers."""
    config.addinivalue_line("markers", "unit: Fast tests, no external dependencies")
    config.addinivalue_line("markers", "integration: Tests that may make LLM calls")
    config.addinivalue_line("markers", "slow: Tests that take a long time")
