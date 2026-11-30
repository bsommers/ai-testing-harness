# input/

Configuration and fixtures consumed by the harness (not generated run output).

## `targets/`

Created by `ai-test init owasp`:

| File | Purpose |
|------|---------|
| `local_stub.json` | Default stub target (`kind: local_stub`) |
| `openai_compatible.example.json` | Template for live OpenAI-compatible APIs |

Point `ai-test run --target` at these paths, or use the `stub` shortcut without files.

Do not store API keys here—use environment variables (see `.env.example`).