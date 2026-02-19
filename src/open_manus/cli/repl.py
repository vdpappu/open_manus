"""Main entry point for Open Manus agent."""

import uuid
from typing import Any

from langchain_core.messages import AIMessage, HumanMessage
from langgraph.graph.state import CompiledStateGraph
from langgraph.types import Command, Interrupt
from rich.console import Console
from rich.panel import Panel

from open_manus.agent import AgentContext, create_agent
from open_manus.core.config import get_settings
from open_manus.core.logging import setup_logging

console = Console()

# CLI commands
QUIT_COMMANDS = {"/quit", "/exit", "quit", "exit"}
NEW_SESSION_COMMANDS = {"/new", "/clear"}
RESET_COMMAND = "/reset"

WELCOME_BODY = (
    "[bold blue]Open Manus[/bold blue]\n"
    "AI agent that solves problems by writing and executing Python code.\n\n"
    "Commands:\n"
    "  [dim]/quit[/dim]  - Exit the agent\n"
    "  [dim]/new[/dim]   - Start new session\n"
    "  [dim]/reset[/dim] - Reset Python environment (clears variables)"
)


def get_or_create_thread_id() -> str:
    """Load thread_id from file or create a new one.

    This enables session resume across process restarts.
    """
    config = get_settings()
    config.workspace_path.mkdir(parents=True, exist_ok=True)

    if config.thread_id_file.exists():
        thread_id = config.thread_id_file.read_text().strip()
        if thread_id:
            return thread_id

    # Create new thread_id
    thread_id = str(uuid.uuid4())
    config.thread_id_file.write_text(thread_id)
    return thread_id


def save_thread_id(thread_id: str) -> None:
    """Save thread_id to file."""
    config = get_settings()
    config.workspace_path.mkdir(parents=True, exist_ok=True)
    config.thread_id_file.write_text(thread_id)


def display_welcome() -> None:
    """Display welcome message."""
    console.print(Panel(WELCOME_BODY, title="Welcome", border_style="blue"))


def display_tool_call(tool_name: str, tool_args: dict[str, Any]) -> None:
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
    elif tool_name == "browser_use":
        task = tool_args.get("task", "")
        preview = task[:60] + "..." if len(task) > 60 else task
        console.print(f"  [dim]→ Browser: {preview}[/dim]")
    elif tool_name == "terminate":
        console.print("  [dim]→ Task complete[/dim]")
    elif tool_name == "ask_human":
        console.print("  [dim]→ Asking for input...[/dim]")


def _handle_message_stream(data: Any, streaming_content: bool) -> bool:
    """Handle token streaming from a message event.

    Args:
        data: Tuple of (message_chunk, metadata) from stream
        streaming_content: Whether we're currently mid-stream

    Returns:
        Updated streaming_content flag
    """
    msg_chunk, _metadata = data
    if not hasattr(msg_chunk, "content") or not msg_chunk.content:
        return streaming_content

    content = msg_chunk.content
    if isinstance(content, str) and content:
        streaming_content = True
        console.print(content, end="")
    elif isinstance(content, list):
        for block in content:
            if isinstance(block, dict) and block.get("type") == "text":
                text = block.get("text", "")
                if text:
                    streaming_content = True
                    console.print(text, end="")

    return streaming_content


def _handle_update_event(
    data: Any,
    result_messages: list[Any],
) -> Interrupt | None:
    """Handle an update event from the agent stream.

    Args:
        data: Update event data keyed by node name
        result_messages: List to append collected messages to

    Returns:
        Interrupt if one was found, None otherwise
    """
    if "__interrupt__" in data:
        interrupts = data["__interrupt__"]
        if interrupts:
            return interrupts[0]  # type: ignore[no-any-return]
        return None

    for _node_name, node_output in data.items():
        if "messages" in node_output:
            for msg in node_output["messages"]:
                result_messages.append(msg)
                if isinstance(msg, AIMessage) and msg.tool_calls:
                    for tool_call in msg.tool_calls:
                        display_tool_call(tool_call["name"], tool_call["args"])

    return None


def stream_agent(
    agent: CompiledStateGraph,  # type: ignore[type-arg]
    input_data: dict[str, Any] | Command,  # type: ignore[type-arg]
    config: dict[str, Any],
) -> tuple[list[Any], Interrupt | None]:
    """Stream agent execution with token-by-token output.

    Args:
        agent: The compiled agent graph
        input_data: Input to the agent (messages or Command)
        config: Config with thread_id for checkpointing

    Returns:
        Tuple of (collected messages, interrupt if any)
    """
    result_messages: list[Any] = []
    interrupt_value: Interrupt | None = None
    streaming_content = False

    for event in agent.stream(
        input_data,
        config=config,  # type: ignore[arg-type]
        stream_mode=["messages", "updates"],
    ):
        mode, data = event

        if mode == "messages":
            streaming_content = _handle_message_stream(data, streaming_content)
        elif mode == "updates":
            if streaming_content:
                console.print()
                streaming_content = False
            interrupt = _handle_update_event(data, result_messages)
            if interrupt is not None:
                interrupt_value = interrupt

    if streaming_content:
        console.print()

    return result_messages, interrupt_value


def run_agent(
    agent: CompiledStateGraph,  # type: ignore[type-arg]
    user_message: str,
    config: dict[str, Any],
) -> None:
    """Run the agent, streaming output directly to console.

    Handles interrupts (ask_human) by prompting user and resuming.

    Args:
        agent: The compiled agent graph
        user_message: The user's input message
        config: Config with thread_id for checkpointing
    """
    input_data: dict[str, Any] | Command = {"messages": [HumanMessage(content=user_message)]}  # type: ignore[type-arg]

    while True:
        _messages, interrupt = stream_agent(agent, input_data, config)

        if interrupt is not None:
            # Agent is asking for human input
            question = interrupt.value
            console.print()
            console.print(Panel(
                str(question),
                title="[bold yellow]Agent needs input[/bold yellow]",
                border_style="yellow",
            ))
            user_response = console.input(
                "[bold yellow]Your response:[/bold yellow] "
            ).strip()

            # Resume with user's response
            input_data = Command(resume=user_response)
        else:
            # No interrupt - agent completed (output already streamed)
            console.print()  # Final newline
            return


def main() -> None:
    """Main REPL loop."""
    setup_logging()
    display_welcome()

    with AgentContext() as ctx:
        console.print("[dim]Loading agent...[/dim]")
        agent = create_agent(ctx.checkpointer)
        console.print("[green]Agent ready![/green]\n")

        # Thread ID for checkpointing - persisted to file for session resume
        thread_id = get_or_create_thread_id()
        console.print(f"[dim]Session: {thread_id[:8]}...[/dim]\n")

        try:
            while True:
                try:
                    user_input = console.input("[bold green]You:[/bold green] ").strip()

                    if not user_input:
                        continue

                    if user_input.lower() in QUIT_COMMANDS:
                        console.print("[dim]Goodbye![/dim]")
                        break

                    if user_input.lower() in NEW_SESSION_COMMANDS:
                        # Start a new conversation with fresh thread_id
                        thread_id = str(uuid.uuid4())
                        save_thread_id(thread_id)
                        ctx.reset_browser()
                        console.print(f"[dim]New session: {thread_id[:8]}...[/dim]\n")
                        continue

                    if user_input.lower() == RESET_COMMAND:
                        ctx.reset_sandbox()
                        console.print("[dim]Python environment reset. Variables cleared.[/dim]\n")
                        continue

                    # Config with thread_id for checkpointing
                    config = {"configurable": {"thread_id": thread_id}}

                    console.print("[bold blue]Agent:[/bold blue] ", end="")
                    run_agent(agent, user_input, config)

                except KeyboardInterrupt:
                    console.print("\n[dim]Interrupted. Type /quit to exit.[/dim]")
                except Exception as e:
                    console.print(f"[red]Error: {e}[/red]")
        finally:
            pass  # AgentContext __exit__ handles cleanup


if __name__ == "__main__":
    main()
