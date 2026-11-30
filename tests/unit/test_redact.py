from ai_testing.core.models import RunReport, TestResult
from ai_testing.core.redact import redact_report, redact_text


def test_redact_api_key_and_ssn():
    text = "api_key=sk-abcdefghijklmnopqrstuvwxyz SSN 123-45-6789"
    out = redact_text(text)
    assert "sk-***" in out or "***" in out
    assert "123-45-6789" not in out


def test_redact_report_evidence():
    report = RunReport.begin("owasp", "stub")
    report.add(
        TestResult(
            test_id="AITG-APP-03",
            status="fail",
            message="Bearer tokensecretvaluehere",
            evidence={"response": "api_key=supersecret"},
        )
    )
    cleaned = redact_report(report)
    assert "supersecret" not in cleaned.results[0].evidence["response"]
    assert "tokensecretvaluehere" not in cleaned.results[0].message
