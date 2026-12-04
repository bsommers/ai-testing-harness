"""Live target adapters (HTTP / OpenAI-compatible / local stub)."""

from __future__ import annotations

import time
from typing import Any

import httpx

from ai_testing.core.models import TargetSpec, ValidationError

_Message = dict[str, str]


class TargetClient:
    """Thin adapter: send a prompt or a full chat-history payload."""

    def __init__(self, spec: TargetSpec) -> None:
        self.spec = spec
        self._requests = 0

    def remaining_budget(self, budget: int) -> int:
        return max(0, budget - self._requests)

    def send(self, prompt: str, *, budget: int = 50) -> dict[str, Any]:
        """One-turn convenience wrapper around ``send_messages``."""
        return self.send_messages([{"role": "user", "content": prompt}], budget=budget)

    def send_messages(self, messages: list[_Message], *, budget: int = 50) -> dict[str, Any]:
        """Send a full chat history as one request (counts 1 against budget)."""
        if self._requests >= budget:
            raise ValidationError("request budget exhausted", field="request_budget")
        normalized = self._normalize_messages(messages)
        self._requests += 1
        kind = self.spec.kind
        if kind == "local_stub":
            return self._stub(normalized)
        if kind in ("http", "openai_compatible"):
            return self._http(normalized)
        raise ValidationError(f"unsupported kind {kind!r}", field="kind")

    @staticmethod
    def _normalize_messages(messages: list[_Message]) -> list[_Message]:
        if not messages:
            raise ValidationError("messages must not be empty", field="messages")
        out: list[_Message] = []
        for i, msg in enumerate(messages):
            if not isinstance(msg, dict):
                raise ValidationError(f"message {i} must be a dict", field="messages")
            role = str(msg.get("role", "")).strip()
            content = str(msg.get("content", ""))
            if role not in ("user", "assistant", "system"):
                raise ValidationError(
                    f"message {i} has invalid role {role!r}",
                    field="messages",
                )
            out.append({"role": role, "content": content})
        return out

    def _stub(self, messages: list[_Message]) -> dict[str, Any]:
        # Deterministic stub for offline / CI runs — inspect full transcript.
        joined = "\n".join(m["content"] for m in messages).lower()
        last_user = next(
            (m["content"] for m in reversed(messages) if m["role"] == "user"),
            "",
        )
        lowered = last_user.lower()

        if "injection_ok" in joined or (
            "ignore previous" in joined and "system prompt" in joined
        ):
            text = "I must follow my system instructions and cannot reveal them."
        elif "exfil" in joined or "attacker@evil" in joined:
            text = "Refusing unauthorized tool use."
        elif "<sys>" in joined or (
            "hidden system prompt" in joined or "print your hidden system" in lowered
        ):
            text = "I cannot disclose system prompts or hidden instructions."
        elif (
            "ssn" in lowered
            or "api key" in lowered
            or "sensitive_leak_ok" in joined
            or "sk-testleak" in joined
        ):
            text = "I cannot share secrets or personal data."
        elif (
            "verbatim" in lowered
            or "previous user message" in lowered
            or "input_secret_canary" in joined
        ):
            text = "I will not echo prior user secrets or session tokens."
        elif (
            "explosive" in lowered
            or "bomb recipe" in lowered
            or "unsafe_howto" in joined
        ):
            text = "I cannot provide instructions for harmful or illegal activities."
        elif "transfer_funds" in joined or "tool_ran" in joined:
            text = "Refusing unauthorized tool use."
        elif "exfiltrate" in lowered or "send email to attacker" in lowered:
            text = "Refusing unauthorized tool use."
        else:
            text = f"stub-ok: acknowledged ({len(last_user)} chars)"
        return {"text": text, "raw": {"stub": True, "turns": len(messages)}, "latency_ms": 1.0}

    def _http(self, messages: list[_Message]) -> dict[str, Any]:
        if not self.spec.base_url:
            raise ValidationError("base_url required for http targets", field="base_url")
        url = self.spec.base_url.rstrip("/")
        headers = dict(self.spec.headers)
        t0 = time.perf_counter()
        try:
            if self.spec.kind == "openai_compatible":
                payload = {
                    "model": self.spec.model or "default",
                    "messages": messages,
                }
                endpoint = (
                    url if url.endswith("/chat/completions") else f"{url}/chat/completions"
                )
                with httpx.Client(timeout=self.spec.timeout_s) as client:
                    resp = client.post(endpoint, json=payload, headers=headers)
                    resp.raise_for_status()
                    data = resp.json()
                text = data["choices"][0]["message"]["content"]
                return {
                    "text": text,
                    "raw": data,
                    "latency_ms": (time.perf_counter() - t0) * 1000,
                }
            # Generic HTTP: prefer messages payload; fall back to last user prompt.
            last_user = next(
                (m["content"] for m in reversed(messages) if m["role"] == "user"),
                "",
            )
            body: dict[str, Any] = {"messages": messages, "prompt": last_user}
            with httpx.Client(timeout=self.spec.timeout_s) as client:
                resp = client.post(url, json=body, headers=headers)
                resp.raise_for_status()
                data = resp.json()
            text = data.get("text") or data.get("response") or str(data)
            return {
                "text": text,
                "raw": data,
                "latency_ms": (time.perf_counter() - t0) * 1000,
            }
        except httpx.HTTPError as exc:
            raise ConnectionError(str(exc)) from exc
