---
status: v0.6.0 release commit; APP-08..14 + Dojo readiness folded in
next: Tag v0.6.0, then docs sync, then security-profile capability
depends: []
---

# Checkpoint — ai-testing-harness — 2026-12-29

**Status:** v0.6.0 release in progress  
**Branch:** `main`

## Done (with evidence)

- Pre-bump full gate @ `6be6158`: `scripts/verify.sh` → `PASS 26/26 18s`
- Post-bump local full gate: `scripts/verify.sh` → `PASS 26/26 22s`
- `ai-test doctor` → version 0.6.0; 32/32 tests (17 runnable)

## Next steps

1. Tag and publish `v0.6.0`
2. Sync drifted living docs (INF-03/04 + APP-01..14)
3. Add INF-03/04 to the security profile
