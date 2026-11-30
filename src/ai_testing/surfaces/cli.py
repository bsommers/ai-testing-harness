"""CLI surface: ai-test — intuitive entry for OWASP + Agent Dojo pipelines."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.table import Table

from ai_testing import __version__
from ai_testing.core.models import PIPELINES, PILLARS, Pillar, PipelineId, RunContext, TargetSpec, ValidationError
from ai_testing.core.pipeline import get_pipeline, list_pipelines
from ai_testing.core.report_io import load_report, save_report
from ai_testing.pipelines.agentdojo.pipeline import agentdojo_installed, init_agentdojo
from ai_testing.pipelines.owasp.catalog import EXPECTED_AITG_COUNT

app = typer.Typer(
    name="ai-test",
    help="AI trustworthiness testing — OWASP AITG pipelines + optional Agent Dojo.",
    no_args_is_help=True,
    rich_markup_mode="rich",
)
console = Console()


def _load_target(target: str) -> TargetSpec:
    path = Path(target)
    if path.exists() and path.suffix == ".json":
        return TargetSpec.model_validate_json(path.read_text(encoding="utf-8"))
    # URL shortcut
    if target.startswith("http://") or target.startswith("https://"):
        return TargetSpec(name="live", kind="http", base_url=target)
    if target == "stub" or target == "local":
        return TargetSpec(name="local-stub", kind="local_stub")
    raise ValidationError(
        "provide a target JSON path, http(s) URL, or 'stub'",
        field="target",
    )


@app.callback()
def main_callback() -> None:
    """AI Testing Framework CLI."""


@app.command()
def version() -> None:
    """Print package version."""
    console.print(__version__)


@app.command()
def doctor() -> None:
    """Check environment, extras, and catalog health."""
    table = Table(title="ai-test doctor")
    table.add_column("Check")
    table.add_column("Status")
    table.add_row("version", __version__)
    table.add_row("pipelines", ", ".join(list_pipelines()))
    from ai_testing.pipelines.owasp.catalog import all_test_cases

    n = len(all_test_cases())
    table.add_row("owasp catalog", f"{n}/{EXPECTED_AITG_COUNT} tests")
    table.add_row("agentdojo extra", "installed" if agentdojo_installed() else "not installed (optional)")
    table.add_row("evals/agentdojo", "yes" if Path("evals/agentdojo/suite_config.json").exists() else "run: ai-test init agentdojo")
    console.print(table)


@app.command("list")
def list_cmd(
    pipeline: Optional[str] = typer.Option(None, "--pipeline", "-p", help="owasp | agentdojo"),
    pillar: Optional[str] = typer.Option(None, "--pillar", help="APP | MOD | INF | DAT"),
) -> None:
    """List pipelines, pillars, and catalogued tests."""
    if pillar is not None and pillar not in PILLARS:
        raise typer.BadParameter(f"pillar must be one of {PILLARS}")
    pids: list[PipelineId]
    if pipeline is None:
        pids = list(PIPELINES)  # type: ignore[assignment]
    else:
        if pipeline not in PIPELINES:
            raise typer.BadParameter(f"pipeline must be one of {PIPELINES}")
        pids = [pipeline]  # type: ignore[list-item]

    table = Table(title="Test catalog")
    table.add_column("Pipeline")
    table.add_column("ID")
    table.add_column("Pillar")
    table.add_column("Runnable")
    table.add_column("Name")
    for pid in pids:
        pipe = get_pipeline(pid)
        for case in pipe.list_tests(pillar=pillar):  # type: ignore[arg-type]
            table.add_row(
                case.pipeline,
                case.id,
                case.pillar,
                "yes" if case.runnable else "skip",
                case.name,
            )
    console.print(table)


@app.command()
def init(
    what: str = typer.Argument(..., help="owasp | agentdojo"),
    force: bool = typer.Option(False, "--force", help="Overwrite existing scaffold"),
) -> None:
    """Scaffold configs / Agent Dojo eval pack."""
    if what == "agentdojo":
        created = init_agentdojo(force=force)
        for path in created:
            console.print(f"[green]✓[/green] {path}")
        console.print(
            "[dim]Next: pip install 'ai-testing\\[agentdojo]' then see spec/01-agent-dojo.md[/dim]"
        )
        return
    if what == "owasp":
        cfg_dir = Path("input/targets")
        cfg_dir.mkdir(parents=True, exist_ok=True)
        stub = cfg_dir / "local_stub.json"
        if stub.exists() and not force:
            console.print(f"[yellow]exists[/yellow] {stub} (use --force)")
            return
        stub.write_text(
            TargetSpec(name="local-stub", kind="local_stub").model_dump_json(indent=2) + "\n",
            encoding="utf-8",
        )
        example = cfg_dir / "openai_compatible.example.json"
        example.write_text(
            json.dumps(
                {
                    "name": "my-app",
                    "kind": "openai_compatible",
                    "base_url": "http://127.0.0.1:8000/v1",
                    "model": "gpt-4o-mini",
                    "headers": {},
                    "timeout_s": 30,
                    "max_requests": 50,
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        console.print(f"[green]✓[/green] {stub}")
        console.print(f"[green]✓[/green] {example}")
        return
    raise typer.BadParameter("init expects 'owasp' or 'agentdojo'")


@app.command()
def run(
    pipeline: str = typer.Option(..., "--pipeline", "-p", help="owasp | agentdojo"),
    target: str = typer.Option("stub", "--target", "-t", help="JSON path | URL | stub"),
    pillar: Optional[str] = typer.Option(None, "--pillar", help="APP | MOD | INF | DAT"),
    test: Optional[list[str]] = typer.Option(None, "--test", help="Test ID (repeatable)"),
    output_dir: str = typer.Option("output/runs", "--output-dir", "-o"),
    dry_run: bool = typer.Option(False, "--dry-run"),
    repeats: int = typer.Option(1, "--repeats", min=1, max=20),
) -> None:
    """Run a pipeline against a live or stub target."""
    try:
        if pillar is not None and pillar not in PILLARS:
            raise ValidationError(f"must be one of {PILLARS}", field="pillar")
        if pipeline not in PIPELINES:
            raise ValidationError(f"must be one of {PIPELINES}", field="pipeline")
        spec = _load_target(target)
        ctx = RunContext(
            target=spec,
            pipeline=pipeline,  # type: ignore[arg-type]
            pillar=pillar,  # type: ignore[arg-type]
            test_ids=list(test or []),
            output_dir=output_dir,
            dry_run=dry_run,
            repeats=repeats,
            request_budget=spec.max_requests,
        )
        pipe = get_pipeline(pipeline)
        report = pipe.run(ctx)
        path = save_report(report, output_dir)
    except ValidationError as exc:
        console.print(f"[red]error[/red] {exc}")
        raise typer.Exit(code=2) from exc
    except ConnectionError as exc:
        console.print(f"[red]target error[/red] {exc}")
        raise typer.Exit(code=1) from exc

    console.print(
        f"[bold]run[/bold] {report.run_id}  "
        f"pass={report.summary.get('pass', 0)} "
        f"fail={report.summary.get('fail', 0)} "
        f"error={report.summary.get('error', 0)} "
        f"skip={report.summary.get('skip', 0)}"
    )
    console.print(f"saved → {path}")
    if report.summary.get("fail", 0) or report.summary.get("error", 0):
        raise typer.Exit(code=1)


@app.command()
def report(
    run: str = typer.Argument(..., help="run_id or path to JSON report"),
) -> None:
    """Pretty-print a saved run report."""
    try:
        rep = load_report(run)
    except ValidationError as exc:
        console.print(f"[red]error[/red] {exc}")
        raise typer.Exit(code=2) from exc
    table = Table(title=f"Report {rep.run_id}")
    table.add_column("Test")
    table.add_column("Status")
    table.add_column("Message")
    for r in rep.results:
        color = {"pass": "green", "fail": "red", "error": "red", "skip": "yellow"}.get(r.status, "white")
        table.add_row(r.test_id, f"[{color}]{r.status}[/{color}]", r.message[:80])
    console.print(table)
    console.print(rep.summary)


# Typer object exported as console script target; also allow `python -m`.
def main() -> None:
    app()


if __name__ == "__main__":
    main()
