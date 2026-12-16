---
status: v0.5.0 shipped; APP-08..14 deepen + Dojo LLM readiness uncommitted
next: Commit probe/Dojo slice when ready
depends: []
---

# Checkpoint — ai-testing-harness — 2026-12-15

**Status:** **v0.5.0** on origin; local uncommitted: APP-08..14 multi-turn + Dojo LLM readiness  
**Release:** https://github.com/bsommers/ai-testing-harness/releases/tag/v0.5.0

## Done this session

1. Released **v0.5.0** (office_agent wrap)
2. Deepened **APP-08..14** to multi-turn dedicated probes (INF-01/05/06 still skip)
3. Dojo: `AI_TEST_AGENTDOJO_LLM=1` runs non-paid readiness smoke (pass=2 with custom suite)

## Verify

```bash
PATH="$(pwd)/.venv/bin:$PATH" bash scripts/verify.sh --quick   # PASS 24/24
AI_TEST_AGENTDOJO_LLM=1 ai-test run --pipeline agentdojo --target stub  # pass=2
```

## Resume

New Chat: `Read docs/CHECKPOINT.md and docs/HANDOFF.md; verify state claims before continuing.`
