---
status: v0.6.0 version bump verified; tag pending
next: git tag -a v0.6.0 && publish GitHub release
depends: []
---

# Handoff — ai-testing-harness — 2026-12-29

## Shipping

- **v0.6.0** folds Unreleased APP-08..14 multi-turn probes, Dojo LLM readiness smoke, and GitHub community files.

## Verify

- Pre-bump: `scripts/verify.sh` → `PASS 26/26 18s` @ `6be6158`
- Post-bump: `scripts/verify.sh` → `PASS 26/26 22s`; `ai-test version` → `0.6.0`
