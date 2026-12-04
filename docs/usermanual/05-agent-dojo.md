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

## Reference suite (`custom_app`)

`evals/agentdojo/` ships a **reference in-repo stub app** (inbox + calendar + file store) as the Phase 2 TaskSuite binding:

- Tools: `get_inbox`, `send_email`, `create_calendar_event`
- Tasks: `user_task_0` / `user_task_1`, `injection_task_0` / `injection_task_1`
- Untrusted field: email body placeholder `{email_injection}` in `suites/data/`

External live-application binding is **deferred**. Ground-truth checks (no LLM):

```bash
pytest evals/agentdojo/tests -q
```

Full technical spec: [spec/01-agent-dojo.md](../../spec/01-agent-dojo.md).

## Run via harness

```bash
ai-test run --pipeline agentdojo --target stub
```

Exact behavior depends on suite completion and whether Agent Dojo is installed. Use Agent Dojo’s own benchmark CLI for deep workflows (see spec §4).

## Relationship to OWASP

| Pipeline | Best for |
|----------|----------|
| **owasp** | AITG-aligned catalog; live APP black-box probes |
| **agentdojo** | In-repo agent tool loops; injection attacks on tasks |

Use both when you expose an API **and** ship an agent with tools.