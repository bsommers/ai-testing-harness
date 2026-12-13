---
status: v0.4.0 shipped; office_agent wrap uncommitted
next: Commit unreleased office_agent binding (ask user) or next feature
depends: []
---

# Handoff — ai-testing-harness — 2026-12-12

## Where we are

- **Tagged:** `v0.4.0` on origin
- **Uncommitted:** `examples/office_agent` + Dojo suite wrap + docs/CHANGELOG Unreleased

## Binding pattern

| Layer | Path |
|-------|------|
| App (no AgentDojo) | `examples/office_agent/` |
| Dojo adapters | `evals/agentdojo/suites/custom_env.py` |
| Suite | `evals/agentdojo/suites/task_suite.py` |

```bash
PYTHONPATH=examples python -m office_agent.demo
PATH="$(pwd)/.venv/bin:$PATH" pytest evals/agentdojo/tests -q
PATH="$(pwd)/.venv/bin:$PATH" bash scripts/verify.sh --quick   # expect PASS 23/23
```

## Gotchas

1. Suite import needs `examples/` on `sys.path` (`suites/_paths.py`, conftest, suite_loader).
2. Keep domain tools free of `Depends`; only adapters use AgentDojo.
3. `check_injectable` defaults False.

## Next options

- Commit the unreleased wrap
- Wrap a different real app using the same pattern
- Deepen APP-08..14 / remaining INF skips
