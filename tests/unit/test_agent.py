"""Unit tests for agent module."""

import pytest
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph.state import CompiledStateGraph

from open_manus.agent import create_agent, get_checkpointer


@pytest.mark.unit
class TestAgent:
    """Tests for agent creation and configuration."""

    def test_create_agent_returns_compiled_graph(self) -> None:
        """Test that create_agent returns a CompiledStateGraph."""
        agent = create_agent()
        assert isinstance(agent, CompiledStateGraph)

    def test_get_checkpointer_returns_sqlite_saver(self) -> None:
        """Test that get_checkpointer returns the SqliteSaver instance."""
        checkpointer = get_checkpointer()
        assert isinstance(checkpointer, SqliteSaver)

    def test_checkpointer_is_singleton(self) -> None:
        """Test that get_checkpointer returns the same instance."""
        cp1 = get_checkpointer()
        cp2 = get_checkpointer()
        assert cp1 is cp2

    def test_agent_has_checkpointer_configured(self) -> None:
        """Test that the agent is created with checkpointer enabled."""
        agent = create_agent()
        # CompiledStateGraph with checkpointer has a checkpointer attribute
        assert agent.checkpointer is not None
        assert isinstance(agent.checkpointer, BaseCheckpointSaver)
