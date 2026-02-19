"""Agent package: graph definition, context, and prompts."""

from open_manus.agent.context import AgentContext
from open_manus.agent.graph import create_agent
from open_manus.agent.prompts import (
    AGENT_SYSTEM_PROMPT_BASE,
    SCRATCHPAD_SECTION_TEMPLATE,
    get_system_prompt,
)

__all__ = [
    "AgentContext",
    "create_agent",
    "AGENT_SYSTEM_PROMPT_BASE",
    "SCRATCHPAD_SECTION_TEMPLATE",
    "get_system_prompt",
]
