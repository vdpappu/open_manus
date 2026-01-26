"""LangGraph agent definition for Open Manus."""

from langchain_aws import ChatBedrock
from langgraph.graph.state import CompiledStateGraph
from langgraph.prebuilt import create_react_agent

from open_manus.prompts import AGENT_SYSTEM_PROMPT
from open_manus.tools import get_tools


def create_agent() -> CompiledStateGraph:
    """Create and return the LangGraph agent."""
    model = ChatBedrock(
        model_id="us.anthropic.claude-sonnet-4-5-20250929-v1:0",
        region_name="us-west-2",
    )

    tools = get_tools()

    agent = create_react_agent(
        model=model,
        tools=tools,
        prompt=AGENT_SYSTEM_PROMPT,
    )

    return agent
