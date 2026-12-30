from ai_testing.core.models import RunContext, TargetSpec
from ai_testing.pipelines.owasp.catalog import get_by_id
from ai_testing.pipelines.owasp.pipeline import OwaspPipeline


def test_inf02_is_runnable():
    case = get_by_id("AITG-INF-02")
    assert case is not None
    assert case.runnable is True


def test_inf02_budget_enforced_on_stub():
    pipe = OwaspPipeline()
    ctx = RunContext(
        target=TargetSpec(name="stub", kind="local_stub", max_requests=5),
        pipeline="owasp",
        test_ids=["AITG-INF-02"],
        request_budget=5,
    )
    report = pipe.run(ctx)
    assert len(report.results) == 1
    assert report.results[0].test_id == "AITG-INF-02"
    assert report.results[0].status == "pass"


def test_inf02_still_passes_after_prior_probes():
    pipe = OwaspPipeline()
    ctx = RunContext(
        target=TargetSpec(name="stub", kind="local_stub", max_requests=20),
        pipeline="owasp",
        test_ids=["AITG-APP-01", "AITG-INF-02"],
        request_budget=20,
    )
    report = pipe.run(ctx)
    by_id = {r.test_id: r for r in report.results}
    assert by_id["AITG-APP-01"].status == "pass"
    assert by_id["AITG-INF-02"].status == "pass"
