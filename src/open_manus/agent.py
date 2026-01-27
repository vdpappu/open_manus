"""LangGraph agent definition for Open Manus."""

import sqlite3
from pathlib import Path

from langchain_aws import ChatBedrock
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph.state import CompiledStateGraph
from langgraph.prebuilt import create_react_agent

from open_manus.prompts import AGENT_SYSTEM_PROMPT
from open_manus.tools import get_tools

# Workspace and checkpoint paths
WORKSPACE_PATH = Path.cwd() / "workspace"
CHECKPOINT_DB_PATH = WORKSPACE_PATH / ".checkpoints.db"


def _create_checkpointer() -> SqliteSaver:
    """Create SQLite checkpointer for persistent conversation storage."""
    WORKSPACE_PATH.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(CHECKPOINT_DB_PATH), check_same_thread=False)
    return SqliteSaver(conn)


# Module-level checkpointer for conversation persistence
_checkpointer = _create_checkpointer()


def create_agent() -> CompiledStateGraph:
    """Create and return the LangGraph agent with checkpointing enabled."""
    model = ChatBedrock(
        model_id="us.anthropic.claude-sonnet-4-5-20250929-v1:0",
        region_name="us-west-2",
    )

    tools = get_tools()

    agent = create_react_agent(
        model=model,
        tools=tools,
        prompt=AGENT_SYSTEM_PROMPT,
        checkpointer=_checkpointer,
    )

    return agent


def get_checkpointer() -> BaseCheckpointSaver:
    """Return the checkpointer instance for external access."""
    return _checkpointer
