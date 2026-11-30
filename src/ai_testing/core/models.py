"""Shared contracts for pipelines, targets, and reports."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Literal
from uuid import uuid4

from pydantic import BaseModel, Field, field_validator

Pillar = Literal["APP", "MOD", "INF", "DAT"]
PipelineId = Literal["owasp", "agentdojo"]
ResultStatus = Literal["pass", "fail", "error", "skip"]
TargetKind = Literal["http", "openai_compatible", "local_stub"]

PILLARS: tuple[Pillar, ...] = ("APP", "MOD", "INF", "DAT")
PIPELINES: tuple[PipelineId, ...] = ("owasp", "agentdojo")


class TargetSpec(BaseModel):
    """Where to send live probes."""

    name: str = Field(min_length=1)
    kind: TargetKind = "local_stub"
    base_url: str | None = None
    model: str | None = None
    headers: dict[str, str] = Field(default_factory=dict)
    timeout_s: float = Field(default=30.0, gt=0, le=600)
    max_requests: int = Field(default=50, ge=1, le=10_000)

    @field_validator("name")
    @classmethod
    def _name_strip(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("name must not be empty")
        return v

    @field_validator("base_url")
    @classmethod
    def _url_or_none(cls, v: str | None) -> str | None:
        if v is None:
            return None
        v = v.strip()
        if not v:
            raise ValueError("base_url must not be blank")
        if ".." in v or "\x00" in v:
            raise ValueError("base_url contains illegal characters")
        return v


class TestCase(BaseModel):
    """One catalog entry (OWASP AITG ID or Agent Dojo suite task)."""

    id: str
    name: str
    pillar: Pillar
    pipeline: PipelineId
    domains: tuple[str, ...] = ()
    source: str = ""
    runnable: bool = False
    skip_reason: str | None = None


class TestResult(BaseModel):
    __test__ = False  # not a pytest test class
    test_id: str
    status: ResultStatus
    message: str
    evidence: dict[str, Any] = Field(default_factory=dict)
    duration_ms: float = 0.0


class RunContext(BaseModel):
    """Execution knobs shared by every pipeline."""

    target: TargetSpec
    pipeline: PipelineId
    pillar: Pillar | None = None
    test_ids: list[str] = Field(default_factory=list)
    output_dir: str = "output/runs"
    dry_run: bool = False
    repeats: int = Field(default=1, ge=1, le=20)
    request_budget: int = Field(default=50, ge=0, le=10_000)


class RunReport(BaseModel):
    run_id: str
    pipeline: PipelineId
    target: str
    started_at: str
    finished_at: str
    results: list[TestResult] = Field(default_factory=list)
    summary: dict[str, int] = Field(default_factory=dict)

    @classmethod
    def begin(cls, pipeline: PipelineId, target_name: str) -> RunReport:
        now = datetime.now(timezone.utc).isoformat()
        return cls(
            run_id=str(uuid4()),
            pipeline=pipeline,
            target=target_name,
            started_at=now,
            finished_at=now,
            results=[],
            summary={"pass": 0, "fail": 0, "error": 0, "skip": 0},
        )

    def add(self, result: TestResult) -> None:
        self.results.append(result)
        self.summary[result.status] = self.summary.get(result.status, 0) + 1

    def finish(self) -> RunReport:
        self.finished_at = datetime.now(timezone.utc).isoformat()
        return self


class ValidationError(ValueError):
    """Contract validation failure with a field hint."""

    def __init__(self, message: str, *, field: str | None = None) -> None:
        self.field = field
        super().__init__(message if field is None else f"{field}: {message}")
