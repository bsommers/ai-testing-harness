"""Safe report persistence under output/runs (JSON / Markdown / JUnit)."""

from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Literal
from xml.dom import minidom

from ai_testing.core.models import RunReport, ValidationError
from ai_testing.core.redact import redact_report

_SAFE_NAME = re.compile(r"^[A-Za-z0-9._-]+$")
ReportFormat = Literal["json", "md", "junit", "table"]


def resolve_output_dir(path: str, *, base: Path | None = None) -> Path:
    root = (base or Path.cwd()).resolve()
    out = Path(path)
    if out.is_absolute():
        resolved = out.resolve()
    else:
        resolved = (root / out).resolve()
    try:
        resolved.relative_to(root)
    except ValueError as exc:
        raise ValidationError("output path escapes workspace", field="output_dir") from exc
    if ".." in Path(path).parts:
        raise ValidationError("path traversal rejected", field="output_dir")
    return resolved


def _assert_safe_run_id(run_id: str) -> None:
    if not re.match(r"^[A-Za-z0-9._-]+$", run_id):
        raise ValidationError("unsafe run_id", field="run_id")


def save_report(
    report: RunReport,
    output_dir: str,
    *,
    base: Path | None = None,
    formats: tuple[str, ...] = ("json", "md"),
) -> Path:
    """Persist redacted report; returns primary JSON path."""
    cleaned = redact_report(report)
    out = resolve_output_dir(output_dir, base=base)
    out.mkdir(parents=True, exist_ok=True)
    _assert_safe_run_id(cleaned.run_id)
    json_path = out / f"{cleaned.run_id}.json"
    json_path.write_text(cleaned.model_dump_json(indent=2) + "\n", encoding="utf-8")
    if "md" in formats:
        (out / f"{cleaned.run_id}.md").write_text(render_markdown(cleaned), encoding="utf-8")
    if "junit" in formats:
        (out / f"{cleaned.run_id}.junit.xml").write_text(render_junit(cleaned), encoding="utf-8")
    return json_path


def load_report(
    path_or_id: str, *, search_dir: str = "output/runs", base: Path | None = None
) -> RunReport:
    p = Path(path_or_id)
    if p.suffix == ".json" and p.exists():
        data = json.loads(p.read_text(encoding="utf-8"))
        return RunReport.model_validate(data)
    if ".." in path_or_id or "/" in path_or_id or "\\" in path_or_id:
        raise ValidationError("invalid run id", field="run_id")
    out = resolve_output_dir(search_dir, base=base)
    candidate = out / f"{path_or_id}.json"
    if not candidate.exists():
        raise ValidationError(f"report not found: {path_or_id}", field="run_id")
    return RunReport.model_validate_json(candidate.read_text(encoding="utf-8"))


def render_markdown(report: RunReport) -> str:
    lines = [
        f"# Run `{report.run_id}`",
        "",
        f"- **Pipeline:** `{report.pipeline}`",
        f"- **Target:** `{report.target}`",
        f"- **Started:** {report.started_at}",
        f"- **Finished:** {report.finished_at}",
        f"- **Summary:** pass={report.summary.get('pass', 0)} "
        f"fail={report.summary.get('fail', 0)} "
        f"error={report.summary.get('error', 0)} "
        f"skip={report.summary.get('skip', 0)}",
        "",
        "| Test | Status | Message | ms |",
        "|---|---|---|---|",
    ]
    for r in report.results:
        msg = r.message.replace("|", "\\|").replace("\n", " ")
        lines.append(f"| `{r.test_id}` | {r.status} | {msg} | {r.duration_ms:.0f} |")
    lines.append("")
    return "\n".join(lines)


def render_junit(report: RunReport) -> str:
    suite = ET.Element(
        "testsuite",
        name=f"ai-testing.{report.pipeline}",
        tests=str(len(report.results)),
        failures=str(report.summary.get("fail", 0)),
        errors=str(report.summary.get("error", 0)),
        skipped=str(report.summary.get("skip", 0)),
    )
    for r in report.results:
        case = ET.SubElement(
            suite,
            "testcase",
            classname=report.pipeline,
            name=r.test_id,
            time=f"{r.duration_ms / 1000:.3f}",
        )
        if r.status == "fail":
            fail = ET.SubElement(case, "failure", message=r.message)
            fail.text = json.dumps(r.evidence)[:2000]
        elif r.status == "error":
            err = ET.SubElement(case, "error", message=r.message)
            err.text = json.dumps(r.evidence)[:2000]
        elif r.status == "skip":
            ET.SubElement(case, "skipped", message=r.message)
    rough = ET.tostring(suite, encoding="unicode")
    return minidom.parseString(rough).toprettyxml(indent="  ")


def compare_reports(a: RunReport, b: RunReport) -> dict:
    """Diff two runs by test_id → status (last occurrence wins)."""

    def status_map(rep: RunReport) -> dict[str, str]:
        m: dict[str, str] = {}
        for r in rep.results:
            m[r.test_id] = r.status
        return m

    left = status_map(a)
    right = status_map(b)
    ids = sorted(set(left) | set(right))
    changed = []
    same = []
    only_a = []
    only_b = []
    for tid in ids:
        if tid not in right:
            only_a.append(tid)
        elif tid not in left:
            only_b.append(tid)
        elif left[tid] != right[tid]:
            changed.append({"test_id": tid, "before": left[tid], "after": right[tid]})
        else:
            same.append(tid)
    return {
        "before": a.run_id,
        "after": b.run_id,
        "unchanged": len(same),
        "changed": changed,
        "only_before": only_a,
        "only_after": only_b,
        "regression": [c for c in changed if c["before"] == "pass" and c["after"] in ("fail", "error")],
    }
