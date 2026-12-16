---
status: RELEASED v0.5.0
next: APP-08..14 deepen → Dojo LLM readiness smoke
depends: []
---

# Handoff — ai-testing-harness — 2026-12-15

## Where we are

- **Tag:** `v0.5.0` — office_agent example + custom_app wrap
- **Binding:** `examples/office_agent` → `evals/agentdojo/suites/custom_env.py`

## Verify

```bash
PATH="$(pwd)/.venv/bin:$PATH" ai-test version   # 0.5.0
PATH="$(pwd)/.venv/bin:$PATH" bash scripts/verify.sh --quick
```

## Gotchas

1. Suite needs `examples/` on `sys.path`
2. Domain tools stay AgentDojo-free; adapters use `Depends`
3. `check_injectable` defaults False
4. INF-01/05/06 remain skip (supply chain / fine-tune / theft need adapters)
