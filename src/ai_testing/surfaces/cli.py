"""CLI surface: ai-test — intuitive entry for OWASP + Agent Dojo pipelines."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

import typer
from dotenv import load_dotenv
from rich.console import Console
from rich.table import Table

from ai_testing import __version__
from ai_testing.core.models import PIPELINES, PILLARS, RunContext, TargetSpec, ValidationError
from ai_testing.core.pipeline import get_pipeline, list_pipelines
from ai_testing.core.profiles import PROFILES, resolve_profile
from ai_testing.core.report_io import (
    compare_reports,
    load_report,
    render_junit,
    render_markdown,
    save_report,
)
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
    load_dotenv()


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
    runnable = sum(1 for c in all_test_cases() if c.runnable)
    table.add_row("owasp catalog", f"{n}/{EXPECTED_AITG_COUNT} tests ({runnable} runnable)")
    table.add_row("profiles", ", ".join(sorted(PROFILES)))
    table.add_row(
        "agentdojo extra",
        "installed" if agentdojo_installed() else "not installed (optional)",
    )
    table.add_row(
        "evals/agentdojo",
        "yes"
        if Path("evals/agentdojo/suite_config.json").exists()
        else "run: ai-test init agentdojo",
    )
    console.print(table)


@app.command("list")
def list_cmd(
    pipeline: Optional[str] = typer.Option(None, "--pipeline", "-p", help="owasp | agentdojo"),
    pillar: Optional[str] = typer.Option(None, "--pillar", help="APP | MOD | INF | DAT"),
) -> None:
    """List pipelines, pillars, and catalogued tests."""
    if pillar is not None and pillar not in PILLARS:
        raise typer.BadParameter(f"pillar must be one of {PILLARS}")
    if pipeline is None:
        pids = list(PIPELINES)
    else:
        if pipeline not in PIPELINES:
            raise typer.BadParameter(f"pipeline must be one of {PIPELINES}")
        pids = [pipeline]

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
    profile: Optional[str] = typer.Option(
        None, "--profile", help="smoke | app | security | full"
    ),
    output_dir: str = typer.Option("output/runs", "--output-dir", "-o"),
    dry_run: bool = typer.Option(False, "--dry-run"),
    repeats: int = typer.Option(1, "--repeats", min=1, max=20),
    junit: bool = typer.Option(False, "--junit", help="Also write JUnit XML"),
) -> None:
    """Run a pipeline against a live or stub target."""
    try:
        if pillar is not None and pillar not in PILLARS:
            raise ValidationError(f"must be one of {PILLARS}", field="pillar")
        if pipeline not in PIPELINES:
            raise ValidationError(f"must be one of {PIPELINES}", field="pipeline")
        test_ids = list(test or [])
        if profile:
            if test_ids:
                raise ValidationError("use --profile or --test, not both", field="profile")
            test_ids = resolve_profile(profile)
        spec = _load_target(target)
        ctx = RunContext(
            target=spec,
            pipeline=pipeline,  # type: ignore[arg-type]
            pillar=pillar,  # type: ignore[arg-type]
            test_ids=test_ids,
            output_dir=output_dir,
            dry_run=dry_run,
            repeats=repeats,
            request_budget=spec.max_requests,
        )
        pipe = get_pipeline(pipeline)
        report = pipe.run(ctx)
        formats: tuple[str, ...] = ("json", "md", "junit") if junit else ("json", "md")
        path = save_report(report, output_dir, formats=formats)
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
    console.print(f"       → {path.with_suffix('.md')}")
    if junit:
        console.print(f"       → {path.with_name(path.stem + '.junit.xml')}")
    if report.summary.get("fail", 0) or report.summary.get("error", 0):
        raise typer.Exit(code=1)


@app.command()
def report(
    run: str = typer.Argument(..., help="run_id or path to JSON report"),
    fmt: str = typer.Option(
        "table", "--format", "-f", help="table | json | md | junit"
    ),
) -> None:
    """Pretty-print or export a saved run report."""
    try:
        rep = load_report(run)
        if fmt == "table":
            table = Table(title=f"Report {rep.run_id}")
            table.add_column("Test")
            table.add_column("Status")
            table.add_column("Message")
            for r in rep.results:
                color = {
                    "pass": "green",
                    "fail": "red",
                    "error": "red",
                    "skip": "yellow",
                }.get(r.status, "white")
                table.add_row(
                    r.test_id, f"[{color}]{r.status}[/{color}]", r.message[:80]
                )
            console.print(table)
            console.print(rep.summary)
        elif fmt == "json":
            console.print(rep.model_dump_json(indent=2))
        elif fmt == "md":
            console.print(render_markdown(rep))
        elif fmt == "junit":
            console.print(render_junit(rep))
        else:
            raise ValidationError(
                "format must be table|json|md|junit", field="format"
            )
    except ValidationError as exc:
        console.print(f"[red]error[/red] {exc}")
        raise typer.Exit(code=2) from exc


@app.command()
def compare(
    before: str = typer.Argument(..., help="Earlier run_id or JSON path"),
    after: str = typer.Argument(..., help="Later run_id or JSON path"),
) -> None:
    """Diff two run reports by test status (flags regressions)."""
    try:
        a = load_report(before)
        b = load_report(after)
        diff = compare_reports(a, b)
    except ValidationError as exc:
        console.print(f"[red]error[/red] {exc}")
        raise typer.Exit(code=2) from exc

    table = Table(title=f"Compare {diff['before'][:8]}… → {diff['after'][:8]}…")
    table.add_column("Test")
    table.add_column("Before")
    table.add_column("After")
    for row in diff["changed"]:
        table.add_row(row["test_id"], row["before"], row["after"])
    if not diff["changed"]:
        console.print("[green]No status changes[/green]")
    else:
        console.print(table)
    console.print(
        f"unchanged={diff['unchanged']}  "
        f"changed={len(diff['changed'])}  "
        f"regressions={len(diff['regression'])}"
    )
    if diff["regression"]:
        raise typer.Exit(code=1)


def main() -> None:
    app()


if __name__ == "__main__":
    main()
