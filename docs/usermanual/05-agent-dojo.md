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

## Implement your suite

Follow the full technical spec:

- [spec/01-agent-dojo.md](../../spec/01-agent-dojo.md)

You will customize `evals/agentdojo/` (TaskEnvironment, tools, UserTasks, InjectionTasks).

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