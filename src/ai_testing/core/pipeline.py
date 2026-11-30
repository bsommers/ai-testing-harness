"""Pipeline protocol and registry."""

from __future__ import annotations

from typing import Protocol

from ai_testing.core.models import (
    PIPELINES,
    Pillar,
    PipelineId,
    RunContext,
    RunReport,
    TestCase,
    ValidationError,
)


class Pipeline(Protocol):
    id: PipelineId

    def list_tests(self, pillar: Pillar | None = None) -> list[TestCase]: ...

    def run(self, ctx: RunContext) -> RunReport: ...


_REGISTRY: dict[PipelineId, Pipeline] = {}


def register(pipeline: Pipeline) -> Pipeline:
    _REGISTRY[pipeline.id] = pipeline
    return pipeline


def get_pipeline(pipeline_id: PipelineId | str) -> Pipeline:
    if pipeline_id not in PIPELINES:
        raise ValidationError(
            f"unknown pipeline {pipeline_id!r}; choose one of {PIPELINES}",
            field="pipeline",
        )
    if pipeline_id not in _REGISTRY:
        # Lazy import to keep optional extras out of import path.
        _ensure_loaded(pipeline_id)  # type: ignore[arg-type]
    return _REGISTRY[pipeline_id]


def list_pipelines() -> list[PipelineId]:
    for pid in PIPELINES:
        _ensure_loaded(pid)
    return list(PIPELINES)


def _ensure_loaded(pipeline_id: PipelineId) -> None:
    if pipeline_id in _REGISTRY:
        return
    if pipeline_id == "owasp":
        from ai_testing.pipelines.owasp.pipeline import OwaspPipeline

        register(OwaspPipeline())
    elif pipeline_id == "agentdojo":
        from ai_testing.pipelines.agentdojo.pipeline import AgentDojoPipeline

        register(AgentDojoPipeline())
