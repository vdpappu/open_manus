"""LangGraph agent definition for Open Manus."""

import sqlite3

from langchain.agents import create_agent as langchain_create_agent
from langchain.agents.middleware import dynamic_prompt
from langchain.agents.middleware.types import ModelRequest
from langchain_aws import ChatBedrock
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph.state import CompiledStateGraph

from open_manus.core.config import get_settings
from open_manus.prompts import get_system_prompt
from open_manus.tools import get_tools


def _create_checkpointer() -> SqliteSaver:
    """Create SQLite checkpointer for persistent conversation storage."""
    config = get_settings()
    config.workspace_path.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(config.checkpoint_db_path), check_same_thread=False)
    return SqliteSaver(conn)


# Module-level checkpointer for conversation persistence
_checkpointer = _create_checkpointer()


@dynamic_prompt
def scratchpad_prompt(request: ModelRequest) -> str:
    """Generate system prompt with scratchpad content on each invocation."""
    return get_system_prompt()


def create_agent() -> CompiledStateGraph:
    """Create and return the LangGraph agent with checkpointing enabled."""
    config = get_settings()

    model = ChatBedrock(
        model_id=config.model_id,
        region_name=config.aws_region,
    )

    tools = get_tools()

    agent = langchain_create_agent(
        model=model,
        tools=tools,
        middleware=[scratchpad_prompt],
        checkpointer=_checkpointer,
    )

    return agent


def get_checkpointer() -> BaseCheckpointSaver:
    """Return the checkpointer instance for external access."""
    return _checkpointer
