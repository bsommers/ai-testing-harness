from pathlib import Path

from ai_testing.core.models import RunReport, TestResult
from ai_testing.core.report_io import compare_reports, render_junit, render_markdown, save_report


def _rep(run_id: str, status: str) -> RunReport:
    r = RunReport.begin("owasp", "stub")
    r.run_id = run_id
    r.add(TestResult(test_id="AITG-APP-01", status=status, message="x"))  # type: ignore[arg-type]
    return r.finish()


def test_compare_detects_regression():
    a = _rep("aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa", "pass")
    b = _rep("bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb", "fail")
    diff = compare_reports(a, b)
    assert len(diff["regression"]) == 1
    assert diff["changed"][0]["before"] == "pass"


def test_markdown_and_junit_render():
    r = _rep("cccccccc-cccc-cccc-cccc-cccccccccccc", "skip")
    md = render_markdown(r)
    assert "AITG-APP-01" in md
    assert "| skip |" in md
    junit = render_junit(r)
    assert "<skipped" in junit
    assert "AITG-APP-01" in junit


def test_save_writes_md(tmp_path: Path):
    r = _rep("dddddddd-dddd-dddd-dddd-dddddddddddd", "pass")
    path = save_report(r, str(tmp_path / "runs"), base=tmp_path, formats=("json", "md"))
    assert path.exists()
    assert path.with_suffix(".md").exists()
