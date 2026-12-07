from __future__ import annotations

import json
from typing import Any, Optional

import typer
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

from gravel import Gravel, ExecutionResult


app = typer.Typer(
    name="gravel",
    help="Gravel — A Python-native AWS operations framework.",
    rich_markup_mode="rich",
)

console = Console()


@app.command(name="list")
def list_modules(
    ctx: typer.Context,
) -> None:
    """List all registered modules."""
    g: Gravel = ctx.obj
    modules = g.list_modules()

    if not modules:
        console.print("[yellow]No modules registered.[/yellow]")
        console.print("Use [bold]gravel run <module>[/bold] to execute a module.")
        raise typer.Exit()

    table = Table(title="Available Modules")
    table.add_column("Name", style="cyan", no_wrap=True)
    table.add_column("Description", style="white")
    table.add_column("Permissions", style="dim")

    for name, meta in sorted(modules.items()):
        perms = ", ".join(meta.permissions) if meta.permissions else "—"
        table.add_row(name, meta.description, perms)

    console.print(table)


@app.command()
def info(
    ctx: typer.Context,
    module_name: str = typer.Argument(..., help="Dotted module name, e.g. ec2.list_instances"),
) -> None:
    """Show detailed information about a module."""
    g: Gravel = ctx.obj
    meta = g.get_module_info(module_name)

    if meta is None:
        console.print(f"[red]Module '{module_name}' not found.[/red]")
        console.print("Use [bold]gravel list[/bold] to see available modules.")
        raise typer.Exit(code=1)

    console.print(Panel(
        f"[bold]Name:[/bold] {meta.name}\n"
        f"[bold]Description:[/bold] {meta.description}\n"
        f"[bold]Permissions:[/bold] {', '.join(meta.permissions) if meta.permissions else '—'}",
        title=f"Module: {meta.name}",
    ))


@app.command()
def run(
    ctx: typer.Context,
    module_name: str = typer.Argument(..., help="Dotted module name, e.g. ec2.list_instances"),
    param: Optional[list[str]] = typer.Option(
        None, "--param", "-p",
        help="Parameter as key=value (can be repeated, e.g. -p state=running -p max_results=50)",
    ),
    dry_run: bool = typer.Option(False, "--dry-run", help="Simulate execution without making changes"),
    region: Optional[str] = typer.Option(None, "--region", help="AWS region override"),
    profile: Optional[str] = typer.Option(None, "--profile", help="AWS profile override"),
) -> None:
    """Execute a module."""
    g: Gravel = ctx.obj

    # Parse --param key=value pairs into a dict with type inference
    params: dict[str, Any] = {}
    if param:
        for p in param:
            if "=" not in p:
                console.print(f"[red]Invalid parameter format: '{p}'[/red]")
                console.print("Use [bold]--param key=value[/bold] (e.g. --param state=running)")
                raise typer.Exit(code=1)
            key, value = p.split("=", 1)
            # Try to parse as JSON for lists, dicts, numbers, booleans, nulls
            try:
                params[key] = json.loads(value)
            except (json.JSONDecodeError, ValueError):
                params[key] = value

    console.print(f"[dim]Executing [bold]{module_name}[/bold]...[/dim]")

    result: ExecutionResult = g.execute(
        module_name,
        dry_run=dry_run,
        region=region,
        profile=profile,
        **params,
    )

    if result.status == "error":
        console.print(f"[red]✗ {result.module_name} failed[/red]")
        console.print(f"  [red]Error:[/red] {result.error}")
        raise typer.Exit(code=1)

    # Success — pretty-print the result
    console.print(f"[green]✓ {result.module_name} completed[/green]")
    console.print(f"  [dim]Execution ID:[/dim] {result.execution_id}")
    console.print(f"  [dim]Duration:[/dim] {result.duration_ms:.0f}ms")

    if result.data:
        console.print()
        console.print(Panel(
            _format_result(result.data),
            title="Result",
        ))


def _format_result(data: dict, indent: int = 0) -> str:
    """Format a result dict as indented key: value lines."""
    lines: list[str] = []
    prefix = "  " * indent
    for key, value in data.items():
        if isinstance(value, list):
            lines.append(f"{prefix}[bold]{key}:[/bold] ({len(value)} items)")
            for item in value:
                if isinstance(item, dict):
                    lines.append(f"{prefix}  - {_format_result(item, indent + 2)}")
                else:
                    lines.append(f"{prefix}  - {item}")
        elif isinstance(value, dict):
            lines.append(f"{prefix}[bold]{key}:[/bold]")
            for k, v in value.items():
                lines.append(f"{prefix}  {k}: {v}")
        else:
            lines.append(f"{prefix}[bold]{key}:[/bold] {value}")
    return "\n".join(lines)


@app.callback()
def main(
    ctx: typer.Context,
    region: Optional[str] = typer.Option(None, "--region", help="Default AWS region"),
    profile: Optional[str] = typer.Option(None, "--profile", help="Default AWS profile"),
) -> None:
    """Gravel — AWS operations framework."""
    g = Gravel(region=region, profile=profile)
    g.discover("gravel.modules")
    ctx.obj = g