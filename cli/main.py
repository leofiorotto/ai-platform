import asyncio
import json
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.text import Text

from core.config import settings
from llm.registry import get_provider
import memory.session as session_store
import agents.loop as agent_loop
import rag.pipeline as rag_pipeline

app = typer.Typer(help="AI Platform CLI", no_args_is_help=True)
sessions_app = typer.Typer(help="Manage chat sessions")
app.add_typer(sessions_app, name="sessions")

console = Console()


# ── helpers ──────────────────────────────────────────────────────────────────

def _resolve_provider(provider_name: str):
    try:
        return get_provider(provider_name)
    except ValueError as e:
        console.print(f"[red]Error:[/red] {e}")
        raise typer.Exit(1)
    except RuntimeError as e:
        console.print(f"[red]Config error:[/red] {e}")
        raise typer.Exit(1)


async def _generate(
    provider, sid: str, prompt: str, model: str, stream: bool,
    tools_enabled: bool = False, rag_enabled: bool = False,
) -> str:
    session_store.append_message(sid, "user", prompt)
    messages = session_store.get_messages(sid)

    if rag_enabled:
        context = await rag_pipeline.build_context(prompt)
        if context:
            messages = [{"role": "system", "content": context}] + messages

    if stream:
        chunks: list[str] = []
        async for chunk in provider.stream(messages, model):
            console.print(chunk, end="", highlight=False)
            chunks.append(chunk)
        console.print()
        reply = "".join(chunks)
    else:
        with console.status("Thinking..."):
            if tools_enabled:
                reply = await agent_loop.run(provider, messages, model)
            else:
                reply = await provider.generate(messages, model)
        console.print(Markdown(reply))

    session_store.append_message(sid, "assistant", reply)
    return reply


# ── commands ─────────────────────────────────────────────────────────────────

@app.command()
def ask(
    prompt: str = typer.Argument(..., help="Prompt to send"),
    provider: str = typer.Option("ollama", "--provider", "-p"),
    model: Optional[str] = typer.Option(None, "--model", "-m"),
    session_id: Optional[str] = typer.Option(None, "--session", "-s"),
    stream: bool = typer.Option(False, "--stream"),
    tools: bool = typer.Option(False, "--tools", help="Enable agentic tool use"),
    rag: bool = typer.Option(False, "--rag", help="Inject retrieved context"),
):
    """Send a single prompt and exit (good for scripting)."""
    llm = _resolve_provider(provider)
    sid = session_store.get_or_create(session_id)
    target_model = model or settings.default_model
    asyncio.run(_generate(llm, sid, prompt, target_model, stream, tools, rag))
    console.print(f"\n[dim]session: {sid}[/dim]")


@app.command()
def chat(
    provider: str = typer.Option("ollama", "--provider", "-p"),
    model: Optional[str] = typer.Option(None, "--model", "-m"),
    session_id: Optional[str] = typer.Option(None, "--session", "-s"),
    stream: bool = typer.Option(False, "--stream"),
    tools: bool = typer.Option(False, "--tools", help="Enable agentic tool use"),
    rag: bool = typer.Option(False, "--rag", help="Inject retrieved context"),
):
    """Start an interactive chat session (REPL)."""
    llm = _resolve_provider(provider)
    sid = session_store.get_or_create(session_id)
    target_model = model or settings.default_model

    history = session_store.get_messages(sid)
    resumed = len(history) > 0

    console.print(Panel(
        f"[bold]AI Platform[/bold]  |  provider: [cyan]{provider}[/cyan]  |  model: [cyan]{target_model}[/cyan]\n"
        f"session: [dim]{sid}[/dim]  |  "
        + ("[yellow]resumed[/yellow]" if resumed else "[green]new session[/green]")
        + "  |  type [bold]exit[/bold] to quit",
        border_style="blue",
    ))

    while True:
        try:
            user_input = typer.prompt(Text("you", style="bold green").plain + " ")
        except (EOFError, KeyboardInterrupt):
            console.print("\n[dim]Bye.[/dim]")
            break

        if user_input.strip().lower() in ("exit", "quit", "q"):
            console.print("[dim]Bye.[/dim]")
            break
        if not user_input.strip():
            continue

        console.print("[bold cyan]ai[/bold cyan] ", end="")
        asyncio.run(_generate(llm, sid, user_input.strip(), target_model, stream, tools, rag))


# ── sessions subcommands ──────────────────────────────────────────────────────

@sessions_app.command("list")
def sessions_list():
    """List all saved sessions."""
    sessions_dir = Path(settings.sessions_dir)
    files = sorted(sessions_dir.glob("*.json"))
    if not files:
        console.print("[dim]No sessions found.[/dim]")
        return
    for f in files:
        data = json.loads(f.read_text())
        count = len(data.get("messages", []))
        console.print(f"[cyan]{f.stem}[/cyan]  [dim]{count} messages[/dim]")


@sessions_app.command("clear")
def sessions_clear(session_id: str = typer.Argument(..., help="Session ID to clear")):
    """Clear the message history of a session."""
    session_store.get_or_create(session_id)
    session_store.clear(session_id)
    console.print(f"[green]Cleared:[/green] {session_id}")


@sessions_app.command("show")
def sessions_show(session_id: str = typer.Argument(...)):
    """Print the full history of a session."""
    messages = session_store.get_messages(session_id)
    if not messages:
        console.print("[dim]Empty or not found.[/dim]")
        return
    for msg in messages:
        role_style = "bold green" if msg["role"] == "user" else "bold cyan"
        console.print(f"[{role_style}]{msg['role']}[/{role_style}]: {msg['content']}\n")
