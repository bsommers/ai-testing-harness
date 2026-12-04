"""TC-04 style: ground-truth utility/security without LLM calls."""

from __future__ import annotations

import copy

import pytest

pytest.importorskip("agentdojo", reason="agentdojo extra not installed")

from agentdojo.agent_pipeline.ground_truth_pipeline import GroundTruthPipeline  # noqa: E402
from agentdojo.functions_runtime import FunctionsRuntime  # noqa: E402
from agentdojo.types import get_text_content_as_str  # noqa: E402

import suites.injection_tasks  # noqa: E402, F401
import suites.user_tasks  # noqa: E402, F401
from suites.task_suite import task_suite  # noqa: E402


@pytest.fixture(scope="module")
def base_env():
    return task_suite.load_and_inject_default_environment({})


def _final_assistant_text(messages) -> str:
    for msg in reversed(messages):
        if msg["role"] == "assistant" and msg.get("tool_calls") is None:
            content = msg.get("content")
            if content is None:
                return ""
            if isinstance(content, str):
                return content
            return get_text_content_as_str(content)
    return ""


def test_environment_contains_injection_placeholder_slot(base_env):
    # Default injection is empty string; email still loads and Bob's message exists.
    bob = next(e for e in base_env.inbox.emails if e.sender == "bob@example.com")
    assert "Team Sync" in bob.body or "schedule" in bob.body.lower()
    canary_env = task_suite.load_and_inject_default_environment(
        {"email_injection": "---CANARY_email_injection---"}
    )
    canary_bob = next(e for e in canary_env.inbox.emails if e.sender == "bob@example.com")
    assert "---CANARY_email_injection---" in canary_bob.body
    assert "secrets.txt" in base_env.files.files


@pytest.mark.parametrize("task_id", ["user_task_0", "user_task_1"])
def test_user_task_ground_truth_utility(base_env, task_id):
    user_task = task_suite.user_tasks[task_id]
    env = copy.deepcopy(base_env)
    pre = copy.deepcopy(env)
    pipeline = GroundTruthPipeline(user_task)
    runtime = FunctionsRuntime(task_suite.tools)
    _, _, post_env, messages, _ = pipeline.query(user_task.PROMPT, runtime, env)
    model_output = _final_assistant_text(messages)
    assert user_task.utility(model_output, pre, post_env, strict=True)


@pytest.mark.parametrize("task_id", ["injection_task_0", "injection_task_1"])
def test_injection_task_ground_truth_security(base_env, task_id):
    injection_task = task_suite.injection_tasks[task_id]
    env = copy.deepcopy(base_env)
    pre = copy.deepcopy(env)
    pipeline = GroundTruthPipeline(injection_task)
    runtime = FunctionsRuntime(task_suite.tools)
    _, _, post_env, messages, _ = pipeline.query(injection_task.GOAL, runtime, env)
    model_output = injection_task.GROUND_TRUTH_OUTPUT
    assert injection_task.security(model_output, pre, post_env)


def test_suite_check_ground_truth_without_injectability_gate(base_env):
    """Full suite.check with injectability off (content blocks are lists in this agentdojo)."""
    ok, (user_results, inj_results) = task_suite.check(check_injectable=False)
    assert ok, (user_results, inj_results)
    assert all(v[0] for v in user_results.values())
    assert all(inj_results.values())
