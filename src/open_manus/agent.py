"""LangGraph agent definition for Open Manus."""

from langchain_aws import ChatBedrock
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph.state import CompiledStateGraph
from langgraph.prebuilt import create_react_agent

from open_manus.prompts import AGENT_SYSTEM_PROMPT
from open_manus.tools import get_tools

# Module-level checkpointer for conversation persistence
_checkpointer = MemorySaver()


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


def get_checkpointer() -> MemorySaver:
    """Return the checkpointer instance for external access."""
    return _checkpointer
