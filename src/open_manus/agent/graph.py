"""LangGraph agent definition for Open Manus."""

from langchain.agents import create_agent as langchain_create_agent
from langchain.agents.middleware import dynamic_prompt
from langchain.agents.middleware.types import ModelRequest
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph.state import CompiledStateGraph

from open_manus.agent.prompts import get_system_prompt
from open_manus.core.config import get_settings
from open_manus.services.llm import create_agent_llm
from open_manus.tools import get_tools


@dynamic_prompt
def scratchpad_prompt(request: ModelRequest) -> str:
    """Generate system prompt with scratchpad content on each invocation."""
    return get_system_prompt()


def create_agent(checkpointer: BaseCheckpointSaver) -> CompiledStateGraph:  # type: ignore[type-arg]
    """Create and return the LangGraph agent.

    Args:
        checkpointer: Checkpointer for conversation persistence.
                      Provided by AgentContext.
    """
    config = get_settings()
    model = create_agent_llm(config)
    tools = get_tools()

    agent: CompiledStateGraph = langchain_create_agent(  # type: ignore[type-arg]
        model=model,
        tools=tools,
        middleware=[scratchpad_prompt],
        checkpointer=checkpointer,
    )

    return agent
