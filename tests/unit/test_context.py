"""Unit tests for agent context."""

import pytest

from open_manus.context import AgentContext


@pytest.mark.unit
class TestAgentContext:
    """Tests for AgentContext class."""

    def test_context_creation(self) -> None:
        """Test that context can be created."""
        ctx = AgentContext()
        assert ctx is not None
        assert ctx.config is not None

    def test_lazy_initialization(self) -> None:
        """Test that dependencies are created lazily."""
        ctx = AgentContext()
        # Should be None before access
        assert ctx._sandbox is None
        assert ctx._browser is None
        assert ctx._checkpointer is None

        # Access should create them
        sandbox = ctx.sandbox
        assert sandbox is not None
        assert ctx._sandbox is sandbox

        browser = ctx.browser
        assert browser is not None
        assert ctx._browser is browser

        checkpointer = ctx.checkpointer
        assert checkpointer is not None
        assert ctx._checkpointer is checkpointer

    def test_context_manager(self) -> None:
        """Test context manager protocol."""
        with AgentContext() as ctx:
            # Should be able to access properties
            assert ctx.sandbox is not None
            assert ctx.browser is not None
            assert ctx.checkpointer is not None

        # After exit, resources should be cleaned up
        assert ctx._sandbox is None
        assert ctx._browser is None
        assert ctx._checkpointer is None

    def test_cleanup(self) -> None:
        """Test explicit cleanup."""
        ctx = AgentContext()

        # Access to create instances
        _ = ctx.sandbox
        _ = ctx.browser
        _ = ctx.checkpointer

        # Should have instances
        assert ctx._sandbox is not None
        assert ctx._browser is not None
        assert ctx._checkpointer is not None

        # Cleanup should clear them
        ctx.cleanup()
        assert ctx._sandbox is None
        assert ctx._browser is None
        assert ctx._checkpointer is None

    def test_multiple_contexts_independent(self) -> None:
        """Test that multiple contexts are independent."""
        ctx1 = AgentContext()
        ctx2 = AgentContext()

        # Should be different instances
        assert ctx1.sandbox is not ctx2.sandbox
        assert ctx1.browser is not ctx2.browser
        assert ctx1.checkpointer is not ctx2.checkpointer

        ctx1.cleanup()
        ctx2.cleanup()
