---
status: docs and security-profile commits on main; push pending
next: git push origin main
depends: []
---

# Handoff — ai-testing-harness — 2026-12-30

## Shipped

- **v0.6.0** — APP-08..14 multi-turn probes + Dojo LLM readiness  
  https://github.com/bsommers/ai-testing-harness/releases/tag/v0.6.0

## Landed locally

- `7c88629` living-doc sync for APP-01..14 and INF-02/03/04
- `a4c0cdb` security profile INF-03/04, INF-02 relative budget ceiling, default `max_requests` 64

## Verify

```bash
PATH="$(pwd)/.venv/bin:$PATH" bash scripts/verify.sh   # PASS 28/28 15s
ai-test run --pipeline owasp --target stub --profile security  # pass=9
ai-test run --pipeline owasp --target stub                     # pass=17 skip=15
```

Leave `graphify-out/` untracked.
