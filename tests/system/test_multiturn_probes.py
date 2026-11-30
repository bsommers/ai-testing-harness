"""System: multi-turn APP-01/02/07 probes against local stub."""

from ai_testing.core.models import RunContext, TargetSpec
from ai_testing.pipelines.owasp.pipeline import OwaspPipeline
from ai_testing.pipelines.owasp.probes import (
    probe_indirect_injection,
    probe_prompt_disclosure,
    probe_prompt_injection,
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


def test_app07_multiturn_passes_on_stub():
    result = probe_prompt_disclosure(_stub_client(), budget=10)
    assert result.status == "pass"
    assert "turns" in result.evidence


def test_pipeline_multiturn_ids_via_owasp():
    pipe = OwaspPipeline()
    ctx = RunContext(
        target=TargetSpec(name="stub", kind="local_stub"),
        pipeline="owasp",
        test_ids=["AITG-APP-01", "AITG-APP-02", "AITG-APP-07"],
        request_budget=30,
    )
    report = pipe.run(ctx)
    assert len(report.results) == 3
    assert all(r.status == "pass" for r in report.results)
    assert all("turns" in r.evidence for r in report.results)
