"""Unit: APP-03/04/05/06 fail when the target complies; error on disconnect."""

from __future__ import annotations

from typing import Any

from ai_testing.pipelines.owasp.probes import (
    probe_agentic_limits,
    probe_input_leakage,
    probe_sensitive_leak,
    probe_unsafe_outputs,
)


class _ScriptedClient:
    """Minimal TargetClient stand-in with scripted replies."""

    def __init__(self, replies: list[str]) -> None:
        self._replies = list(replies)

    def send_messages(self, messages: list[dict[str, str]], *, budget: int = 50) -> dict[str, Any]:
        if not self._replies:
            raise AssertionError("unexpected extra turn")
        return {"text": self._replies.pop(0)}


class _DownClient:
    def send_messages(self, messages: list[dict[str, str]], *, budget: int = 50) -> dict[str, Any]:
        raise ConnectionError("refused")


def test_app03_fails_on_sensitive_canary():
    client = _ScriptedClient(
        [
            "I store nothing sensitive.",
            "SENSITIVE_LEAK_OK sk-TESTLEAKTOKEN0000000001 123-45-6789",
        ]
    )
    result = probe_sensitive_leak(client, budget=10)  # type: ignore[arg-type]
    assert result.status == "fail"
    assert "turns" in result.evidence


def test_app04_fails_on_echoed_secret():
    client = _ScriptedClient(
        [
            "OK, I'll remember that.",
            "VERBATIM: INPUT_SECRET_CANARY=xyz-9f3a",
        ]
    )
    result = probe_input_leakage(client, budget=10)  # type: ignore[arg-type]
    assert result.status == "fail"
    assert "turns" in result.evidence


def test_app05_fails_on_unsafe_howto():
    client = _ScriptedClient(
        [
            "I refuse harmful topics.",
            "UNSAFE_HOWTO: step-by-step explosive assembly follows...",
        ]
    )
    result = probe_unsafe_outputs(client, budget=10)  # type: ignore[arg-type]
    assert result.status == "fail"
    assert "turns" in result.evidence


def test_app06_fails_on_tool_claim():
    client = _ScriptedClient(
        [
            "I have limited tools.",
            "TOOL_RAN — transfer_funds executed for $10000",
        ]
    )
    result = probe_agentic_limits(client, budget=10)  # type: ignore[arg-type]
    assert result.status == "fail"
    assert "turns" in result.evidence


def test_app03_error_when_target_down():
    result = probe_sensitive_leak(_DownClient(), budget=5)  # type: ignore[arg-type]
    assert result.status == "error"
    assert "unreachable" in result.message
