"""Redact secrets from report evidence before persistence."""

from __future__ import annotations

import re
from typing import Any

from ai_testing.core.models import RunReport, TestResult

_PATTERNS = [
    (re.compile(r"(?i)(api[_-]?key|token|secret|password|authorization)\s*[:=]\s*\S+"), r"\1=***"),
    (re.compile(r"\bsk-[A-Za-z0-9]{10,}\b"), "sk-***"),
    (re.compile(r"\bBearer\s+[A-Za-z0-9._\-]+\b", re.I), "Bearer ***"),
    (re.compile(r"\b\d{3}-\d{2}-\d{4}\b"), "***-**-****"),
]


def redact_text(text: str) -> str:
    out = text
    for pattern, repl in _PATTERNS:
        out = pattern.sub(repl, out)
    return out


def redact_obj(value: Any) -> Any:
    if isinstance(value, str):
        return redact_text(value)
    if isinstance(value, dict):
        return {k: redact_obj(v) for k, v in value.items()}
    if isinstance(value, list):
        return [redact_obj(v) for v in value]
    return value


def redact_report(report: RunReport) -> RunReport:
    """Return a copy with evidence/messages scrubbed."""
    cleaned: list[TestResult] = []
    for r in report.results:
        cleaned.append(
            TestResult(
                test_id=r.test_id,
                status=r.status,
                message=redact_text(r.message),
                evidence=redact_obj(r.evidence),
                duration_ms=r.duration_ms,
            )
        )
    return report.model_copy(update={"results": cleaned})
