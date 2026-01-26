"""Main entry point for Open Manus agent."""

from langchain_core.messages import HumanMessage
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel

from open_manus.agent import create_agent
from open_manus.tools import reset_sandbox, cleanup_sandbox

console = Console()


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


def run_agent(agent: object, messages: list) -> tuple[str, list]:
    """Run the agent with message history and return response + updated history."""
    result = agent.invoke({"messages": messages})

    result_messages = result.get("messages", [])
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

                with console.status("[bold blue]Thinking...[/bold blue]"):
                    response, message_history = run_agent(agent, message_history)

                console.print("[bold blue]Agent:[/bold blue]")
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
