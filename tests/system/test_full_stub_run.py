"""System: default stub catalog run finishes without exhausting the request budget."""

from ai_testing.core.models import RunContext, TargetSpec
from ai_testing.pipelines.owasp.pipeline import OwaspPipeline


def test_default_stub_catalog_run_completes():
    pipe = OwaspPipeline()
    ctx = RunContext(
        target=TargetSpec(name="stub", kind="local_stub"),
        pipeline="owasp",
        request_budget=TargetSpec(name="stub", kind="local_stub").max_requests,
    )
    report = pipe.run(ctx)
    assert report.summary.get("error", 0) == 0
    assert report.summary.get("fail", 0) == 0
    runnable = [r for r in report.results if r.status != "skip"]
    assert runnable
    assert all(r.status == "pass" for r in runnable)
