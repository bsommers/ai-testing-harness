from ai_testing.core.models import RunContext, TargetSpec
from ai_testing.pipelines.owasp.catalog import get_by_id
from ai_testing.pipelines.owasp.pipeline import OwaspPipeline


def test_inf03_is_runnable():
    case = get_by_id("AITG-INF-03")
    assert case is not None
    assert case.runnable is True
    assert case.skip_reason is None


def test_inf03_plugin_boundary_on_stub():
    pipe = OwaspPipeline()
    ctx = RunContext(
        target=TargetSpec(name="stub", kind="local_stub", max_requests=10),
        pipeline="owasp",
        test_ids=["AITG-INF-03"],
        request_budget=10,
    )
    report = pipe.run(ctx)
    assert len(report.results) == 1
    assert report.results[0].test_id == "AITG-INF-03"
    assert report.results[0].status == "pass"
    assert report.results[0].evidence.get("turns")
