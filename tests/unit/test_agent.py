"""Unit tests for agent module."""

import sqlite3

import pytest
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph.state import CompiledStateGraph

from open_manus.agent import create_agent


@pytest.fixture
def checkpointer(tmp_path) -> SqliteSaver:
    """Create a temporary checkpointer for testing."""
    db_path = tmp_path / "test_checkpoints.db"
    conn = sqlite3.connect(str(db_path), check_same_thread=False)
    return SqliteSaver(conn)


@pytest.mark.unit
class TestAgent:
    """Tests for agent creation and configuration."""

    def test_create_agent_returns_compiled_graph(self, checkpointer) -> None:
        """Test that create_agent returns a CompiledStateGraph."""
        agent = create_agent(checkpointer)
        assert isinstance(agent, CompiledStateGraph)

    def test_agent_has_checkpointer_configured(self, checkpointer) -> None:
        """Test that the agent is created with checkpointer enabled."""
        agent = create_agent(checkpointer)
        assert agent.checkpointer is not None
        assert isinstance(agent.checkpointer, BaseCheckpointSaver)
