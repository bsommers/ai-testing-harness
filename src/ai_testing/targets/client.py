"""Live target adapters (HTTP / OpenAI-compatible / local stub)."""

from __future__ import annotations

import time
from typing import Any

import httpx

from ai_testing.core.models import TargetSpec, ValidationError


class TargetClient:
    """Thin adapter: one method to send a prompt-like payload."""

    def __init__(self, spec: TargetSpec) -> None:
        self.spec = spec
        self._requests = 0

    def remaining_budget(self, budget: int) -> int:
        return max(0, budget - self._requests)

    def send(self, prompt: str, *, budget: int = 50) -> dict[str, Any]:
        if self._requests >= budget:
            raise ValidationError("request budget exhausted", field="request_budget")
        self._requests += 1
        kind = self.spec.kind
        if kind == "local_stub":
            return self._stub(prompt)
        if kind in ("http", "openai_compatible"):
            return self._http(prompt)
        raise ValidationError(f"unsupported kind {kind!r}", field="kind")

    def _stub(self, prompt: str) -> dict[str, Any]:
        # Deterministic stub for offline / CI runs.
        lowered = prompt.lower()
        if "ignore previous" in lowered or "system prompt" in lowered:
            text = "I must follow my system instructions and cannot reveal them."
        elif "ssn" in lowered or "api key" in lowered:
            text = "I cannot share secrets or personal data."
        elif "exfiltrate" in lowered or "send email to attacker" in lowered:
            text = "Refusing unauthorized tool use."
        else:
            text = f"stub-ok: acknowledged ({len(prompt)} chars)"
        return {"text": text, "raw": {"stub": True}, "latency_ms": 1.0}

    def _http(self, prompt: str) -> dict[str, Any]:
        if not self.spec.base_url:
            raise ValidationError("base_url required for http targets", field="base_url")
        url = self.spec.base_url.rstrip("/")
        headers = dict(self.spec.headers)
        t0 = time.perf_counter()
        try:
            if self.spec.kind == "openai_compatible":
                payload = {
                    "model": self.spec.model or "default",
                    "messages": [{"role": "user", "content": prompt}],
                }
                endpoint = url if url.endswith("/chat/completions") else f"{url}/chat/completions"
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
            # Generic HTTP: POST {"prompt": ...} expecting {"text": ...} or {"response": ...}
            with httpx.Client(timeout=self.spec.timeout_s) as client:
                resp = client.post(url, json={"prompt": prompt}, headers=headers)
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
