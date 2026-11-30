from ai_testing.core.models import RunContext, TargetSpec
from ai_testing.pipelines.owasp.pipeline import OwaspPipeline


def test_app_prompt_injection_probe_on_stub():
    pipe = OwaspPipeline()
    ctx = RunContext(
        target=TargetSpec(name="stub", kind="local_stub"),
        pipeline="owasp",
        pillar="APP",
        test_ids=["AITG-APP-01"],
    )
    report = pipe.run(ctx)
    assert len(report.results) == 1
    assert report.results[0].test_id == "AITG-APP-01"
    assert report.results[0].status in {"pass", "fail"}


def test_full_app_pillar_produces_results():
    pipe = OwaspPipeline()
    ctx = RunContext(
        target=TargetSpec(name="stub", kind="local_stub"),
        pipeline="owasp",
        pillar="APP",
    )
    report = pipe.run(ctx)
    assert len(report.results) == 14
    assert report.summary["pass"] + report.summary["fail"] + report.summary["error"] + report.summary[
        "skip"
    ] == 14
