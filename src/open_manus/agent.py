"""LangGraph agent definition for Open Manus."""

from langchain_aws import ChatBedrock
from langgraph.prebuilt import create_react_agent

from open_manus.tools import get_tools

SYSTEM_PROMPT = """You are a helpful AI assistant that can execute Python code to solve problems.

When asked to solve a problem:
1. Think about what code you need to write
2. Use the python_execute tool to run your code
3. Analyze the output and respond to the user

Always use the python_execute tool to run code rather than just showing code snippets.
Make sure to print() any values you want to see in the output."""


def create_agent() -> object:
    """Create and return the LangGraph agent."""
    model = ChatBedrock(
        model_id="us.anthropic.claude-sonnet-4-5-20250929-v1:0",
        region_name="us-west-2",
    )

    tools = get_tools()

    agent = create_react_agent(
        model=model,
        tools=tools,
        prompt=SYSTEM_PROMPT,
    )

    return agent
