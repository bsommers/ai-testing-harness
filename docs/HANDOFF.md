---
status: v0.5.0 tagged; APP-08..14 + Dojo LLM readiness local
next: Commit + push unreleased probe/Dojo work (ask user)
depends: []
---

# Handoff — ai-testing-harness — 2026-12-15

## Shipped

- **v0.5.0** — `examples/office_agent` + custom_app wrap  
  https://github.com/bsommers/ai-testing-harness/releases/tag/v0.5.0

## Uncommitted

- Multi-turn **APP-08..14** probes + unit/system tests
- Agent Dojo workspace smoke: opt-in readiness (import + keys; `paid_apis: false`)
- Docs / CHANGELOG Unreleased

## Verify

```bash
PATH="$(pwd)/.venv/bin:$PATH" bash scripts/verify.sh --quick
AI_TEST_AGENTDOJO_LLM=1 PATH="$(pwd)/.venv/bin:$PATH" ai-test run --pipeline agentdojo --target stub
```

## Notes

- INF-01/05/06 remain skip (need adapters)
- Paid AgentDojo benchmarks stay manual CLI
