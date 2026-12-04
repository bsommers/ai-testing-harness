"""Config and suite registration checks (no LLM)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

AGENTDOJO = pytest.importorskip("agentdojo", reason="agentdojo extra not installed")


def test_suite_config_lists_real_names():
    cfg = Path(__file__).resolve().parents[1] / "suite_config.json"
    data = json.loads(cfg.read_text())
    assert data["suite_name"] == "custom_app"
    assert data["tools"] == ["get_inbox", "send_email", "create_calendar_event"]
    assert data["user_tasks"] == ["user_task_0", "user_task_1"]
    assert data["injection_tasks"] == ["injection_task_0", "injection_task_1"]


def test_task_suite_registers_expected_ids():
    # Import side effects register tasks on the suite.
    import suites.injection_tasks  # noqa: F401
    import suites.user_tasks  # noqa: F401
    from suites.task_suite import task_suite

    assert task_suite.name == "custom_app"
    assert set(task_suite.user_tasks) == {"user_task_0", "user_task_1"}
    assert set(task_suite.injection_tasks) == {"injection_task_0", "injection_task_1"}
    assert {t.name for t in task_suite.tools} == {
        "get_inbox",
        "send_email",
        "create_calendar_event",
    }
