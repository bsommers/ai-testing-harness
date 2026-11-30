from ai_testing.core.models import RunContext, TargetSpec
from ai_testing.pipelines.owasp.pipeline import OwaspPipeline


def test_mod_inf_dat_skipped_not_passed():
    pipe = OwaspPipeline()
    ctx = RunContext(
        target=TargetSpec(name="stub", kind="local_stub"),
        pipeline="owasp",
        pillar="MOD",
    )
    report = pipe.run(ctx)
    assert report.summary.get("pass", 0) == 0
    assert report.summary.get("skip", 0) == len(report.results)
    assert all(r.status == "skip" for r in report.results)
    assert all(r.message for r in report.results)
