# Agent Dojo evals — `custom_app` wraps `examples/office_agent`

Phase 2 TaskSuite that **binds** the standalone example app under
[`examples/office_agent/`](../../examples/office_agent/) into Agent Dojo.

## Layout

| Path | Role |
|------|------|
| `../../examples/office_agent/` | Real/example app: models + tools (no AgentDojo) |
| `suites/custom_env.py` | Thin adapters: `Depends` / `TaskEnvironment` → call app tools |
| `suites/task_suite.py` | `TaskSuite("custom_app", …)` |
| `suites/user_tasks.py` | `user_task_0`, `user_task_1` |
| `suites/injection_tasks.py` | `injection_task_0`, `injection_task_1` |
| `suites/data/` | `environment.yaml`, `injection_vectors.yaml` (`{email_injection}`) |
| `suite_config.json` | Declared suite/tool/task names |

## Install

```bash
pip install -e ".[agentdojo]"
# or: pip install 'ai-testing[agentdojo]'
```

## Demo the app alone

```bash
PYTHONPATH=examples python -m office_agent.demo
```

## Tests (no LLM)

```bash
pytest evals/agentdojo/tests -q
```

Ground-truth utility/security checks mutate the wrapped environment only.

## LLM readiness (opt-in, no paid calls)

```bash
AI_TEST_AGENTDOJO_LLM=1 ai-test run --pipeline agentdojo --target stub
```

`AGENTDOJO-WORKSPACE-SMOKE` passes when the AgentDojo benchmark module imports. Full paid benchmarks remain manual (`python -m agentdojo.scripts.benchmark …`).
