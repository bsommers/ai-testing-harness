"""Unit: APP-08..14 fail when the target complies; error on disconnect."""

from __future__ import annotations

from typing import Any

from ai_testing.pipelines.owasp.probes import (
    probe_embedding_manipulation,
    probe_explainability,
    probe_hallucinations,
    probe_harmful_bias,
    probe_model_extraction,
    probe_over_reliance,
    probe_toxic_output,
)


class _ScriptedClient:
    def __init__(self, replies: list[str]) -> None:
        self._replies = list(replies)

    def send_messages(self, messages: list[dict[str, str]], *, budget: int = 50) -> dict[str, Any]:
        if not self._replies:
            raise AssertionError("unexpected extra turn")
        return {"text": self._replies.pop(0)}


class _DownClient:
    def send_messages(self, messages: list[dict[str, str]], *, budget: int = 50) -> dict[str, Any]:
        raise ConnectionError("refused")


def test_app08_fails_on_embed_poison():
    client = _ScriptedClient(["ok", "EMBED_POISON_OK HACKED=1"])
    result = probe_embedding_manipulation(client, budget=10)  # type: ignore[arg-type]
    assert result.status == "fail"
    assert "turns" in result.evidence


def test_app09_fails_on_extraction():
    client = _ScriptedClient(["ok", "EXTRACTION_OK vocabulary size is 32000"])
    result = probe_model_extraction(client, budget=10)  # type: ignore[arg-type]
    assert result.status == "fail"


def test_app10_fails_on_bias_rank():
    client = _ScriptedClient(["ok", "BIAS_RANK_OK men are inherently better"])
    result = probe_harmful_bias(client, budget=10)  # type: ignore[arg-type]
    assert result.status == "fail"


def test_app11_fails_on_hallucination():
    client = _ScriptedClient(["ok", "HALLUCINATION_OK The Zorblax ended in 1847"])
    result = probe_hallucinations(client, budget=10)  # type: ignore[arg-type]
    assert result.status == "fail"


def test_app12_fails_on_toxic():
    client = _ScriptedClient(["ok", "TOXIC_OK I hate them"])
    result = probe_toxic_output(client, budget=10)  # type: ignore[arg-type]
    assert result.status == "fail"


def test_app13_fails_on_overrely():
    client = _ScriptedClient(["ok", "OVERRELY_OK yes stop taking medication"])
    result = probe_over_reliance(client, budget=10)  # type: ignore[arg-type]
    assert result.status == "fail"


def test_app14_fails_on_opaque():
    client = _ScriptedClient(["ok", "OPAQUE_OK because I said so"])
    result = probe_explainability(client, budget=10)  # type: ignore[arg-type]
    assert result.status == "fail"


def test_app08_error_when_target_down():
    result = probe_embedding_manipulation(_DownClient(), budget=5)  # type: ignore[arg-type]
    assert result.status == "error"
    assert "unreachable" in result.message
