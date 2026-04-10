from __future__ import annotations

import json
from pathlib import Path

import typer

from .reporting import summarize_summary_stats
from .validation import validate_summary_stats

app = typer.Typer(help="Minimal tooling for GWAS summary statistics.")


@app.command()
def validate(path: Path) -> None:
    """Validate a GWAS summary-stat file and print a JSON report."""
    report = validate_summary_stats(path)
    typer.echo(json.dumps(report.to_dict(), indent=2))
    raise typer.Exit(code=0 if report.ok else 1)


@app.command()
def summarize(path: Path, top_n: int = 10) -> None:
    """Summarize a GWAS summary-stat file and print a JSON report."""
    report = summarize_summary_stats(path, top_n=top_n)
    typer.echo(json.dumps(report.model_dump(), indent=2))


if __name__ == "__main__":
    app()

