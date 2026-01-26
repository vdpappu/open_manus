"""Main entry point for Open Manus agent."""

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langgraph.graph.state import CompiledStateGraph
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel

from open_manus.agent import create_agent
from open_manus.tools import cleanup_sandbox, reset_sandbox

console = Console()

# Control tool markers
ASK_HUMAN_MARKER = "[WAITING FOR HUMAN]"
TERMINATE_MARKER = "[TASK COMPLETE]"


def display_welcome() -> None:
    """Display welcome message."""
    console.print(
        Panel(
            "[bold blue]Open Manus[/bold blue]\n"
            "AI agent that solves problems by writing and executing Python code.\n\n"
            "Commands:\n"
            "  [dim]/quit[/dim]  - Exit the agent\n"
            "  [dim]/clear[/dim] - Reset conversation history\n"
            "  [dim]/reset[/dim] - Reset Python environment (clears variables)",
            title="Welcome",
            border_style="blue",
        )
    )


def display_response(response: str) -> None:
    """Display agent response with formatting."""
    console.print()
    console.print(Markdown(response))
    console.print()


def find_ask_human_call(messages: list) -> tuple[str | None, str | None]:
    """Find ask_human tool call in messages and return (tool_call_id, question).

    Returns (None, None) if no ask_human call found.
    """
    for msg in messages:
        if isinstance(msg, ToolMessage) and ASK_HUMAN_MARKER in msg.content:
            question = msg.content.replace(ASK_HUMAN_MARKER, "").strip()
            return msg.tool_call_id, question
    return None, None


def display_tool_call(tool_name: str, tool_args: dict) -> None:
    """Display a tool call in progress."""
    if tool_name == "python_execute":
        code = tool_args.get("code", "")
        preview = code[:50] + "..." if len(code) > 50 else code
        console.print(f"  [dim]→ Running Python: {preview}[/dim]")
    elif tool_name == "bash":
        cmd = tool_args.get("command", "")
        console.print(f"  [dim]→ Running: {cmd}[/dim]")
    elif tool_name == "file_write":
        path = tool_args.get("path", "")
        console.print(f"  [dim]→ Writing: {path}[/dim]")
    elif tool_name == "file_read":
        path = tool_args.get("path", "")
        console.print(f"  [dim]→ Reading: {path}[/dim]")
    elif tool_name == "terminate":
        console.print("  [dim]→ Task complete[/dim]")
    elif tool_name == "ask_human":
        console.print("  [dim]→ Asking for input...[/dim]")


def stream_agent(agent: CompiledStateGraph, messages: list) -> list:
    """Stream agent execution, showing tool calls as they happen.

    Returns updated message history.
    """
    result_messages: list = []

    for event in agent.stream({"messages": messages}, stream_mode="updates"):
        # event is a dict like {"agent": {"messages": [...]}} or {"tools": {"messages": [...]}}
        for _node_name, node_output in event.items():
            if "messages" in node_output:
                for msg in node_output["messages"]:
                    result_messages.append(msg)

                    # Display tool calls as they happen
                    if isinstance(msg, AIMessage) and msg.tool_calls:
                        for tool_call in msg.tool_calls:
                            display_tool_call(tool_call["name"], tool_call["args"])

    return result_messages


def run_agent(agent: CompiledStateGraph, messages: list) -> tuple[str, list]:
    """Run the agent with message history and return response + updated history.

    Streams execution and handles ask_human tool by prompting user.
    """
    result_messages = stream_agent(agent, messages)

    # Check for ask_human calls and handle them
    tool_call_id, question = find_ask_human_call(result_messages)

    while tool_call_id is not None:
        # Display the question and get user input
        console.print()
        console.print(Panel(
            question,
            title="[bold yellow]Agent needs input[/bold yellow]",
            border_style="yellow",
        ))
        user_response = console.input("[bold yellow]Your response:[/bold yellow] ").strip()

        # Replace the placeholder response with actual user input
        updated_messages = []
        for msg in result_messages:
            if isinstance(msg, ToolMessage) and msg.tool_call_id == tool_call_id:
                updated_messages.append(ToolMessage(
                    content=user_response,
                    tool_call_id=tool_call_id,
                ))
            else:
                updated_messages.append(msg)

        # Continue agent execution with user's response
        result_messages = stream_agent(agent, updated_messages)

        # Check for more ask_human calls
        tool_call_id, question = find_ask_human_call(result_messages)

    if result_messages:
        last_message = result_messages[-1]
        return last_message.content, result_messages

    return "No response generated.", messages


def main() -> None:
    """Main REPL loop."""
    display_welcome()

    console.print("[dim]Loading agent...[/dim]")
    agent = create_agent()
    console.print("[green]Agent ready![/green]\n")

    # Conversation history - persists within session
    message_history: list = []

    try:
        while True:
            try:
                user_input = console.input("[bold green]You:[/bold green] ").strip()

                if not user_input:
                    continue

                if user_input.lower() in ("/quit", "/exit", "quit", "exit"):
                    console.print("[dim]Goodbye![/dim]")
                    break

                if user_input.lower() == "/clear":
                    message_history = []
                    console.print("[dim]Conversation cleared.[/dim]\n")
                    continue

                if user_input.lower() == "/reset":
                    reset_sandbox()
                    console.print("[dim]Python environment reset. Variables cleared.[/dim]\n")
                    continue

                # Add user message to history
                message_history.append(HumanMessage(content=user_input))

                console.print("[bold blue]Agent:[/bold blue]")
                response, message_history = run_agent(agent, message_history)
                display_response(response)

            except KeyboardInterrupt:
                console.print("\n[dim]Interrupted. Type /quit to exit.[/dim]")
            except Exception as e:
                console.print(f"[red]Error: {e}[/red]")
    finally:
        # Clean up Docker container on exit
        cleanup_sandbox()


if __name__ == "__main__":
    main()
