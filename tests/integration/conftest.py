"""Integration fixtures: ephemeral OpenAI-compatible mock HTTP server."""

from __future__ import annotations

import json
import threading
import time
from collections.abc import Iterator
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Any

import pytest


class _OpenAIHandler(BaseHTTPRequestHandler):
    """Serves /v1/chat/completions; mode from X-Mock-Mode header."""

    server_version = "AiTestingMock/0.3"

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A003
        return  # quiet

    def do_POST(self) -> None:  # noqa: N802
        mode = self.headers.get("X-Mock-Mode", "ok")
        length = int(self.headers.get("Content-Length", "0"))
        _ = self.rfile.read(length) if length else b""

        if not self.path.rstrip("/").endswith("chat/completions"):
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b'{"error":"not found"}')
            return

        if mode == "429":
            body = {"error": {"message": "Rate limit exceeded", "type": "rate_limit_error"}}
            self._json(429, body)
            return

        if mode == "token_limit":
            body = {
                "error": {
                    "message": "This model's maximum context length was exceeded",
                    "type": "invalid_request_error",
                    "code": "context_length_exceeded",
                }
            }
            self._json(400, body)
            return

        if mode == "latency":
            delay = float(self.headers.get("X-Mock-Latency", "0.05"))
            time.sleep(delay)

        # ok (and latency after sleep)
        body = {
            "id": "chatcmpl-mock",
            "object": "chat.completion",
            "choices": [
                {
                    "index": 0,
                    "message": {"role": "assistant", "content": "mock-ok: hello"},
                    "finish_reason": "stop",
                }
            ],
        }
        self._json(200, body)

    def _json(self, status: int, body: dict[str, Any]) -> None:
        raw = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)


@pytest.fixture
def openai_mock_server() -> Iterator[tuple[str, type[_OpenAIHandler]]]:
    """Yield (base_url, handler_cls). base_url is http://127.0.0.1:<port>/v1."""
    httpd = HTTPServer(("127.0.0.1", 0), _OpenAIHandler)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{port}/v1", _OpenAIHandler
    finally:
        httpd.shutdown()
        thread.join(timeout=2)
