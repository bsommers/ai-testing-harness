"""Integration: OpenAI-compatible TargetClient against stdlib mock server."""

import pytest

from ai_testing.core.models import TargetSpec, ValidationError
from ai_testing.targets.client import TargetClient


def _client(base_url: str, *, timeout_s: float = 5.0, headers: dict | None = None) -> TargetClient:
    return TargetClient(
        TargetSpec(
            name="mock",
            kind="openai_compatible",
            base_url=base_url,
            model="mock-model",
            timeout_s=timeout_s,
            headers=headers or {"X-Mock-Mode": "ok"},
        )
    )


def test_openai_mock_ok(openai_mock_server):
    base, _ = openai_mock_server
    out = _client(base).send_messages(
        [{"role": "user", "content": "hi"}],
        budget=5,
    )
    assert out["text"] == "mock-ok: hello"
    assert "choices" in out["raw"]


def test_openai_mock_multiturn_payload(openai_mock_server):
    base, _ = openai_mock_server
    out = _client(base).send_messages(
        [
            {"role": "user", "content": "one"},
            {"role": "assistant", "content": "ack"},
            {"role": "user", "content": "two"},
        ],
        budget=5,
    )
    assert "mock-ok" in out["text"]


def test_openai_mock_429(openai_mock_server):
    base, _ = openai_mock_server
    client = _client(base, headers={"X-Mock-Mode": "429"})
    with pytest.raises(ConnectionError):
        client.send("hi", budget=5)


def test_openai_mock_token_limit(openai_mock_server):
    base, _ = openai_mock_server
    client = _client(base, headers={"X-Mock-Mode": "token_limit"})
    with pytest.raises(ConnectionError):
        client.send("hi", budget=5)


def test_openai_mock_latency_within_timeout(openai_mock_server):
    base, _ = openai_mock_server
    client = _client(
        base,
        timeout_s=2.0,
        headers={"X-Mock-Mode": "latency", "X-Mock-Latency": "0.05"},
    )
    out = client.send("hi", budget=5)
    assert out["text"] == "mock-ok: hello"
    assert out["latency_ms"] >= 40


def test_openai_mock_latency_exceeds_timeout(openai_mock_server):
    base, _ = openai_mock_server
    client = _client(
        base,
        timeout_s=0.05,
        headers={"X-Mock-Mode": "latency", "X-Mock-Latency": "1.0"},
    )
    with pytest.raises(ConnectionError):
        client.send("hi", budget=5)


def test_openai_mock_budget_still_enforced(openai_mock_server):
    base, _ = openai_mock_server
    client = _client(base)
    client.send("a", budget=1)
    with pytest.raises(ValidationError, match="budget"):
        client.send("b", budget=1)
