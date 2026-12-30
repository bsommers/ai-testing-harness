"""System: security profile runs key APP probes plus runnable INF checks."""

from ai_testing.core.models import RunContext, TargetSpec
from ai_testing.core.profiles import resolve_profile
from ai_testing.pipelines.owasp.pipeline import OwaspPipeline


def test_security_profile_runs_inf03_and_inf04_on_stub():
    pipe = OwaspPipeline()
    ids = resolve_profile("security")
    ctx = RunContext(
        target=TargetSpec(name="stub", kind="local_stub", max_requests=50),
        pipeline="owasp",
        test_ids=ids,
        request_budget=50,
    )
    report = pipe.run(ctx)
    by_id = {r.test_id: r for r in report.results}
    assert set(by_id) == set(ids)
    assert by_id["AITG-INF-03"].status == "pass"
    assert by_id["AITG-INF-04"].status == "pass"
    assert by_id["AITG-INF-02"].status == "pass"
    assert report.summary.get("fail", 0) == 0
    assert report.summary.get("error", 0) == 0
    assert report.summary.get("skip", 0) == 0
