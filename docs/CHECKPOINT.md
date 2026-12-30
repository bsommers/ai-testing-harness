---
status: docs sync and security-profile slice pushed to origin/main
next: No pending ship work; next capability is INF-01/05/06 or paid AgentDojo only if asked
depends: []
---

# Checkpoint — ai-testing-harness — 2026-12-30

**Status:** v0.6.0 published; docs sync + security profile INF-03/04 on `origin/main`  
**Branch:** `main` matching `origin/main` after the docs and capability landing  
**Release:** https://github.com/bsommers/ai-testing-harness/releases/tag/v0.6.0

## Done (with evidence)

- **v0.6.0** tagged and published from `5fce4bb`
- Docs sync commit `7c88629` — living docs match APP-01..14 multi-turn and INF-02/03/04 runnable
- Capability commit `a4c0cdb` — security profile includes INF-03/04; INF-02 overflow ceiling is relative; default `max_requests` is 64
- Landing commits `7c88629`, `a4c0cdb`, and `029875d` are on `origin/main`
- Full gate: `scripts/verify.sh` → `PASS 28/28 15s`
- `ai-test run --pipeline owasp --target stub --profile security` → `pass=9 fail=0 error=0 skip=0`
- `ai-test run --pipeline owasp --target stub` → `pass=17 fail=0 error=0 skip=15`

## Notes

- Do not commit `graphify-out/`
- INF-01/05/06 remain skip
- Paid AgentDojo benchmarks stay manual

## Next

No ship step remains. Resume only if a new capability is requested.
