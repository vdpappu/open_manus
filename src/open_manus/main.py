"""Main entry point for Open Manus agent."""

import uuid
from pathlib import Path

from langchain_core.messages import AIMessage, HumanMessage
from langgraph.graph.state import CompiledStateGraph
from langgraph.types import Command, Interrupt
from rich.console import Console
from rich.panel import Panel

from open_manus.agent import create_agent
from open_manus.tools import cleanup_sandbox, reset_browser_session, reset_sandbox

console = Console()

# Thread ID file for session persistence
WORKSPACE_PATH = Path.cwd() / "workspace"
THREAD_ID_FILE = WORKSPACE_PATH / ".thread_id"


def get_or_create_thread_id() -> str:
    """Load thread_id from file or create a new one.

    This enables session resume across process restarts.
    """
    WORKSPACE_PATH.mkdir(parents=True, exist_ok=True)

    if THREAD_ID_FILE.exists():
        thread_id = THREAD_ID_FILE.read_text().strip()
        if thread_id:
            return thread_id

    # Create new thread_id
    thread_id = str(uuid.uuid4())
    THREAD_ID_FILE.write_text(thread_id)
    return thread_id


def save_thread_id(thread_id: str) -> None:
    """Save thread_id to file."""
    WORKSPACE_PATH.mkdir(parents=True, exist_ok=True)
    THREAD_ID_FILE.write_text(thread_id)


def display_welcome() -> None:
    """Display welcome message."""
    console.print(
        Panel(
            "[bold blue]Open Manus[/bold blue]\n"
            "AI agent that solves problems by writing and executing Python code.\n\n"
            "Commands:\n"
            "  [dim]/quit[/dim]  - Exit the agent\n"
            "  [dim]/new[/dim]   - Start new session\n"
            "  [dim]/reset[/dim] - Reset Python environment (clears variables)",
            title="Welcome",
            border_style="blue",
        )
    )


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
    elif tool_name == "browser_use":
        task = tool_args.get("task", "")
        preview = task[:60] + "..." if len(task) > 60 else task
        console.print(f"  [dim]→ Browser: {preview}[/dim]")
    elif tool_name == "terminate":
        console.print("  [dim]→ Task complete[/dim]")
    elif tool_name == "ask_human":
        console.print("  [dim]→ Asking for input...[/dim]")


def stream_agent(
    agent: CompiledStateGraph,
    input_data: dict | Command,
    config: dict,
) -> tuple[list, Interrupt | None]:
    """Stream agent execution with token-by-token output.

    Args:
        agent: The compiled agent graph
        input_data: Input to the agent (messages or Command)
        config: Config with thread_id for checkpointing

    Returns:
        Tuple of (collected messages, interrupt if any)
    """
    result_messages: list = []
    interrupt_value: Interrupt | None = None
    streaming_content = False

    # Use both "messages" (for tokens) and "updates" (for tool calls/interrupts)
    for event in agent.stream(
        input_data,
        config=config,
        stream_mode=["messages", "updates"],
    ):
        mode, data = event

        if mode == "messages":
            # Token streaming - data is (message_chunk, metadata)
            msg_chunk, _metadata = data
            # Only stream AI response text content (not tool calls)
            if hasattr(msg_chunk, "content") and msg_chunk.content:
                content = msg_chunk.content
                # Content can be a string or list of content blocks
                if isinstance(content, str) and content:
                    if not streaming_content:
                        streaming_content = True
                    console.print(content, end="")
                elif isinstance(content, list):
                    for block in content:
                        if isinstance(block, dict) and block.get("type") == "text":
                            text = block.get("text", "")
                            if text:
                                if not streaming_content:
                                    streaming_content = True
                                console.print(text, end="")

        elif mode == "updates":
            # End streaming line if we were streaming
            if streaming_content:
                console.print()  # Newline after streamed content
                streaming_content = False

            # Check for interrupt
            if "__interrupt__" in data:
                interrupts = data["__interrupt__"]
                if interrupts:
                    interrupt_value = interrupts[0]
                continue

            # Process node outputs
            for _node_name, node_output in data.items():
                if "messages" in node_output:
                    for msg in node_output["messages"]:
                        result_messages.append(msg)

                        # Display tool calls
                        if isinstance(msg, AIMessage) and msg.tool_calls:
                            for tool_call in msg.tool_calls:
                                display_tool_call(tool_call["name"], tool_call["args"])

    # Final newline if still streaming
    if streaming_content:
        console.print()

    return result_messages, interrupt_value


def run_agent(
    agent: CompiledStateGraph,
    user_message: str,
    config: dict,
) -> None:
    """Run the agent, streaming output directly to console.

    Handles interrupts (ask_human) by prompting user and resuming.

    Args:
        agent: The compiled agent graph
        user_message: The user's input message
        config: Config with thread_id for checkpointing
    """
    # Initial invocation with user message
    input_data: dict | Command = {"messages": [HumanMessage(content=user_message)]}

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
    display_welcome()

    console.print("[dim]Loading agent...[/dim]")
    agent = create_agent()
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

                if user_input.lower() in ("/quit", "/exit", "quit", "exit"):
                    console.print("[dim]Goodbye![/dim]")
                    break

                if user_input.lower() in ("/new", "/clear"):
                    # Start a new conversation with fresh thread_id
                    thread_id = str(uuid.uuid4())
                    save_thread_id(thread_id)
                    reset_browser_session()  # Close browser for fresh start
                    console.print(f"[dim]New session: {thread_id[:8]}...[/dim]\n")
                    continue

                if user_input.lower() == "/reset":
                    reset_sandbox()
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
        # Clean up Docker container on exit
        cleanup_sandbox()


if __name__ == "__main__":
    main()
