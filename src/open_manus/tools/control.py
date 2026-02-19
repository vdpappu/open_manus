"""Control flow tools: terminate and ask_human."""

from langchain_core.tools import tool
from langgraph.types import interrupt


@tool
def terminate(message: str) -> str:
    """Signal that the task is complete and provide a final message to the user.

    Use this tool when you have successfully completed the user's request.
    Do NOT use this for errors or when you need more information - use ask_human instead.

    Args:
        message: A brief summary of what was accomplished

    Returns:
        The completion message (will be displayed to user and end the conversation turn)
    """
    return f"[TASK COMPLETE] {message}"


@tool
def ask_human(question: str) -> str:
    """Ask the user for clarification or additional information.

    Use this tool when:
    - The request is ambiguous and you need clarification
    - You need information that wasn't provided (file paths, preferences, etc.)
    - You've tried multiple approaches and are stuck
    - You're about to do something destructive and want confirmation

    Do NOT use this for:
    - Reporting errors (just state the error in your response)
    - Asking permission for routine operations

    Args:
        question: The question to ask the user

    Returns:
        The user's response
    """
    response: str = interrupt(question)
    return response
