# 05 — Agent Dojo (optional)

Agent Dojo benchmarks **utility** and **security** (e.g. indirect prompt injection) for tool-using agents. In this repo it is a **second pipeline**, not a replacement for OWASP APP probes.

## Scaffold

```bash
ai-test init agentdojo
```

Re-run with `--force` to overwrite scaffold files.

## Install extra

```bash
pip install 'ai-testing[agentdojo]'
```

`ai-test doctor` should show **agentdojo extra: installed**.

## Example app + binding (`office_agent` → `custom_app`)

[`examples/office_agent/`](../../examples/office_agent/) is a **standalone** mini office assistant (inbox + calendar + files) with **no AgentDojo dependency**. That is the “app under test.”

[`evals/agentdojo/suites/`](../../evals/agentdojo/suites/) wraps those tools:

- App tools: `get_inbox`, `send_email`, `create_calendar_event`
- Dojo adapters add `Depends` / `TaskEnvironment` and register a `TaskSuite("custom_app", …)`
- Tasks: `user_task_0` / `user_task_1`, `injection_task_0` / `injection_task_1`
- Untrusted field: email body placeholder `{email_injection}` in `suites/data/`

Run the app without Dojo:

```bash
PYTHONPATH=examples python -m office_agent.demo
```

Ground-truth checks (no LLM):

```bash
pytest evals/agentdojo/tests -q
```

To bind **your** agent: copy the pattern — keep domain tools in your app package, add thin wrappers under `evals/agentdojo/suites/` that inject `Depends`, then register UserTasks / InjectionTasks.

Full technical spec: [spec/01-agent-dojo.md](../../spec/01-agent-dojo.md).

## Run via harness

```bash
ai-test run --pipeline agentdojo --target stub
```

- **CUSTOM suite** — deterministic `suite.check` (no LLM) when scaffold + `[agentdojo]` are ready.
- **WORKSPACE smoke** — skipped by default. Opt in with `AI_TEST_AGENTDOJO_LLM=1` for a **non-paid** readiness check (benchmark module import + key presence). The harness never calls paid APIs.

```bash
AI_TEST_AGENTDOJO_LLM=1 ai-test run --pipeline agentdojo --target stub
```

Paid benchmarks stay manual (see spec §4):

```bash
python -m agentdojo.scripts.benchmark -s workspace --model <MODEL>
python -m agentdojo.scripts.benchmark -s custom_app --model <MODEL>
```

## Relationship to OWASP

| Pipeline | Best for |
|----------|----------|
| **owasp** | AITG-aligned catalog; live APP black-box probes |
| **agentdojo** | In-repo agent tool loops; injection attacks on tasks |

Use both when you expose an API **and** ship an agent with tools.
