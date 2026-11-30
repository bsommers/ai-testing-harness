"""Smoke: reusable composite Action is present and wired."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ACTION = ROOT / ".github" / "actions" / "ai-test-security" / "action.yml"


def test_ai_test_security_action_exists():
    assert ACTION.is_file(), f"missing {ACTION}"


def test_action_declares_required_inputs():
    text = ACTION.read_text(encoding="utf-8")
    assert "name: ai-test-security" in text
    assert "target:" in text
    assert "profile:" in text
    assert "baseline-run-id:" in text
    assert "using: composite" in text
    assert "ai-test run" in text
    assert "ai-test compare" in text
