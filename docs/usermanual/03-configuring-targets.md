# 03 — Configuring targets

A **target** tells the harness how to reach your system under test.

## Shortcut values

| `--target` value | Behavior |
|------------------|----------|
| `stub` (default) | Local stub; no network |
| `local` | Same as stub |
| `https://host/...` | HTTP target with that base URL |
| `path/to.json` | Load `TargetSpec` from file |

Invalid values produce a validation error (exit **2**).

## JSON target file

After `ai-test init owasp`, edit or copy:

- `input/targets/local_stub.json`  
- `input/targets/openai_compatible.example.json`

Fields (see [contracts/core.md](../contracts/core.md)):

| Field | Meaning |
|-------|---------|
| `name` | Label in reports |
| `kind` | `local_stub` \| `http` \| `openai_compatible` |
| `base_url` | API root (for HTTP kinds) |
| `model` | Model id for compatible APIs |
| `headers` | Auth or tenant headers |
| `timeout_s` | Per-request timeout |
| `max_requests` | Budget cap for the run |

Example run:

```bash
ai-test run --pipeline owasp --target input/targets/openai_compatible.example.json --pillar APP
```

## Secrets

Put API keys in the environment or `.env`, not in committed JSON. Use `headers` only for non-secret routing if your gateway injects auth.

See [.env.example](../../.env.example).

## Request budget

Live runs can consume tokens. Lower `max_requests` while iterating; use `--test` to run a single AITG id during development.