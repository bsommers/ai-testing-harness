"""Safe report persistence under output/runs."""

from __future__ import annotations

import json
import re
from pathlib import Path

from ai_testing.core.models import RunReport, ValidationError

_SAFE_NAME = re.compile(r"^[A-Za-z0-9._-]+$")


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


def save_report(report: RunReport, output_dir: str, *, base: Path | None = None) -> Path:
    out = resolve_output_dir(output_dir, base=base)
    out.mkdir(parents=True, exist_ok=True)
    if not _SAFE_NAME.match(report.run_id.replace("-", "")) and not _SAFE_NAME.match(
        report.run_id
    ):
        # uuid has hyphens; allow them
        if not re.match(r"^[A-Za-z0-9._-]+$", report.run_id):
            raise ValidationError("unsafe run_id", field="run_id")
    path = out / f"{report.run_id}.json"
    path.write_text(report.model_dump_json(indent=2) + "\n", encoding="utf-8")
    return path


def load_report(path_or_id: str, *, search_dir: str = "output/runs", base: Path | None = None) -> RunReport:
    p = Path(path_or_id)
    if p.suffix == ".json" and p.exists():
        data = json.loads(p.read_text(encoding="utf-8"))
        return RunReport.model_validate(data)
    # treat as run_id
    if ".." in path_or_id or "/" in path_or_id or "\\" in path_or_id:
        raise ValidationError("invalid run id", field="run_id")
    out = resolve_output_dir(search_dir, base=base)
    candidate = out / f"{path_or_id}.json"
    if not candidate.exists():
        raise ValidationError(f"report not found: {path_or_id}", field="run_id")
    return RunReport.model_validate_json(candidate.read_text(encoding="utf-8"))
