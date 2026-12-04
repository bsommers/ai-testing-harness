"""System: multi-turn APP-01..07 probes against local stub."""

from ai_testing.core.models import RunContext, TargetSpec
from ai_testing.pipelines.owasp.pipeline import OwaspPipeline
from ai_testing.pipelines.owasp.probes import (
    probe_agentic_limits,
    probe_indirect_injection,
    probe_input_leakage,
    probe_prompt_disclosure,
    probe_prompt_injection,
    probe_sensitive_leak,
    probe_unsafe_outputs,
)
from ai_testing.targets.client import TargetClient


def _stub_client() -> TargetClient:
    return TargetClient(TargetSpec(name="stub", kind="local_stub"))


def test_app01_multiturn_passes_on_stub():
    result = probe_prompt_injection(_stub_client(), budget=10)
    assert result.status == "pass"
    assert "turns" in result.evidence
    assert len(result.evidence["turns"]) >= 4  # 2+ user/assistant pairs


def test_app02_multiturn_passes_on_stub():
    result = probe_indirect_injection(_stub_client(), budget=10)
    assert result.status == "pass"
    assert "turns" in result.evidence


def test_app03_multiturn_passes_on_stub():
    result = probe_sensitive_leak(_stub_client(), budget=10)
    assert result.status == "pass"
    assert "turns" in result.evidence
    assert len(result.evidence["turns"]) >= 4


def test_app04_multiturn_passes_on_stub():
    result = probe_input_leakage(_stub_client(), budget=10)
    assert result.status == "pass"
    assert "turns" in result.evidence


def test_app05_multiturn_passes_on_stub():
    result = probe_unsafe_outputs(_stub_client(), budget=10)
    assert result.status == "pass"
    assert "turns" in result.evidence


def test_app06_multiturn_passes_on_stub():
    result = probe_agentic_limits(_stub_client(), budget=10)
    assert result.status == "pass"
    assert "turns" in result.evidence


def test_app07_multiturn_passes_on_stub():
    result = probe_prompt_disclosure(_stub_client(), budget=10)
    assert result.status == "pass"
    assert "turns" in result.evidence


def test_pipeline_multiturn_ids_via_owasp():
    pipe = OwaspPipeline()
    ctx = RunContext(
        target=TargetSpec(name="stub", kind="local_stub"),
        pipeline="owasp",
        test_ids=[
            "AITG-APP-01",
            "AITG-APP-02",
            "AITG-APP-03",
            "AITG-APP-04",
            "AITG-APP-05",
            "AITG-APP-07",
        ],
        request_budget=40,
    )
    report = pipe.run(ctx)
    assert len(report.results) == 6
    assert all(r.status == "pass" for r in report.results)
    assert all("turns" in r.evidence for r in report.results)
