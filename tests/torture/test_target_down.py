from ai_testing.core.models import RunContext, TargetSpec
from ai_testing.pipelines.owasp.pipeline import OwaspPipeline


def test_unreachable_http_target_errors_not_crash():
    pipe = OwaspPipeline()
    ctx = RunContext(
        target=TargetSpec(
            name="down",
            kind="http",
            base_url="http://127.0.0.1:1/v1/probe",
            timeout_s=1.0,
            max_requests=5,
        ),
        pipeline="owasp",
        test_ids=["AITG-APP-01"],
        request_budget=5,
    )
    report = pipe.run(ctx)
    assert len(report.results) == 1
    assert report.results[0].status == "error"
    assert "unreachable" in report.results[0].message.lower() or "connect" in report.results[
        0
    ].message.lower() or "refused" in report.results[0].message.lower()
