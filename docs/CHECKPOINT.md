---
status: docs sync and security-profile slice committed on main; push pending
next: Push main to origin, then confirm origin/main matches HEAD
depends: []
---

# Checkpoint — ai-testing-harness — 2026-12-30

**Status:** v0.6.0 published; docs sync + security profile INF-03/04 committed  
**Branch:** `main` ahead of `origin/main`  
**Release:** https://github.com/bsommers/ai-testing-harness/releases/tag/v0.6.0

## Done (with evidence)

- **v0.6.0** tagged and published from `5fce4bb`
- Docs sync commit `7c88629` — living docs match APP-01..14 multi-turn and INF-02/03/04 runnable
- Capability commit `a4c0cdb` — security profile includes INF-03/04; INF-02 overflow ceiling is relative; default `max_requests` is 64
- Full gate: `scripts/verify.sh` → `PASS 28/28 15s`
- `ai-test run --pipeline owasp --target stub --profile security` → `pass=9 fail=0 error=0 skip=0`
- `ai-test run --pipeline owasp --target stub` → `pass=17 fail=0 error=0 skip=15`

## Notes

- Do not commit `graphify-out/`
- INF-01/05/06 remain skip
- Paid AgentDojo benchmarks stay manual

## Next

```bash
git push origin main
git status -sb
```
