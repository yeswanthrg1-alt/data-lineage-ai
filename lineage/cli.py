import click
import json
import sys
from rich.console import Console
from rich.syntax import Syntax
from rich.panel import Panel
from rich.table import Table

from .parser import parse_lineage, extract_cte_lineage
from .graph import to_mermaid, to_json, to_markdown
from .ai_enhancer import enhance_lineage

console = Console()


@click.command()
@click.option("--sql", "-s", help="SQL query string")
@click.option("--file", "-f", "sql_file", type=click.Path(exists=True), help="Path to .sql file")
@click.option("--output", "-o", type=click.Choice(["mermaid", "json", "markdown", "all"]), default="mermaid", show_default=True)
@click.option("--enhance/--no-enhance", default=True, help="Use Claude AI for descriptions")
@click.option("--api-key", envvar="ANTHROPIC_API_KEY", help="Anthropic API key")
@click.option("--save", type=click.Path(), help="Save output to file")
def main(sql, sql_file, output, enhance, api_key, save):
    """Generate data lineage graphs from SQL using Claude AI.

    Examples:\n
      python -m lineage.cli --file pipeline.sql --output mermaid\n
      python -m lineage.cli --sql "SELECT a.id FROM orders a JOIN users b ON a.user_id = b.id"\n
      cat pipeline.sql | python -m lineage.cli
    """
    if sql_file:
        with open(sql_file) as f:
            sql_text = f.read()
    elif sql:
        sql_text = sql
    elif not sys.stdin.isatty():
        sql_text = sys.stdin.read()
    else:
        console.print("[red]Provide --sql, --file, or pipe SQL via stdin[/red]")
        raise click.Abort()

    console.print(Panel("[bold blue]data-lineage-ai[/bold blue] — parsing SQL...", expand=False))

    lineages = parse_lineage(sql_text)
    cte_deps = extract_cte_lineage(sql_text)

    if not lineages:
        console.print("[red]No lineage detected in the provided SQL.[/red]")
        return

    console.print(f"[green]Found {len(lineages)} transformation(s)[/green]")

    descriptions = {}
    if enhance:
        if not api_key:
            console.print("[yellow]Set ANTHROPIC_API_KEY to enable AI descriptions.[/yellow]")
        else:
            console.print("[cyan]Enhancing with Claude...[/cyan]")
            try:
                descriptions = enhance_lineage(lineages, api_key)
            except Exception as e:
                console.print(f"[yellow]AI enhancement skipped: {e}[/yellow]")

    result_parts = []

    if output in ("mermaid", "all"):
        diagram = to_mermaid(lineages, descriptions)
        console.print(Panel(Syntax(diagram, "text", theme="monokai"), title="Mermaid Lineage Diagram"))
        result_parts.append(f"```mermaid\n{diagram}\n```")

    if output in ("json", "all"):
        lineage_json = json.dumps(to_json(lineages), indent=2)
        console.print(Panel(Syntax(lineage_json, "json", theme="monokai"), title="JSON Lineage"))
        result_parts.append(lineage_json)

    if output in ("markdown", "all"):
        md = to_markdown(lineages, descriptions)
        console.print(Panel(Syntax(md, "markdown", theme="monokai"), title="Markdown Report"))
        result_parts.append(md)

    if cte_deps:
        t = Table(title="CTE Dependencies", show_header=True)
        t.add_column("CTE", style="cyan")
        t.add_column("Depends On", style="green")
        for cte, deps in cte_deps.items():
            t.add_row(cte, ", ".join(deps) or "base tables")
        console.print(t)

    if save and result_parts:
        with open(save, "w") as f:
            f.write("\n\n".join(result_parts))
        console.print(f"[green]Saved to {save}[/green]")


if __name__ == "__main__":
    main()
