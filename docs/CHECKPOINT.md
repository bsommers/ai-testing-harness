---
status: COMPLETE — v0.3.0 shipped; next phase not started
next: `PATH="$(pwd)/.venv/bin:$PATH" bash scripts/verify.sh --quick`
depends: []
---

# Checkpoint — ai-testing-harness — 2026-12-02

**Status:** COMPLETE — v0.3.0 shipped; ready for next phase  
**Branch:** `main` @ `955cf3b`  
**Working Tree:** clean after this checkpoint commit; tag `v0.3.0`  
**Release:** https://github.com/bsommers/ai-testing-harness/releases/tag/v0.3.0  
**Pages:** https://bsommers.github.io/ai-testing-harness/

## 1. Goal & Context

OWASP-informed AI testing harness for live application targets, with optional Agent Dojo scaffold. Dual-mode: shared core + remote live-target runner + in-repo evals.

## 2. Done (With Evidence)

- **v0.1.0** — CLI, 32 AITG catalog, APP probes, Agent Dojo init, docs + neon-grid Pages
- **v0.2.0** — profiles, MD/JUnit, `compare`, redaction, INF-02, dotenv
- **v0.3.0** (`955cf3b`) — `TargetClient.send_messages`, multi-turn APP-01/02/07, OpenAI mock fixtures, `.github/actions/ai-test-security`
- **Verified 2026-12-02:** `ai-test version` → `0.3.0`; `scripts/verify.sh --quick` → **PASS 20/20 9s**
- Spec/plan: `docs/superpowers/specs/2026-11-30-v0.3.0-multiturn-fixtures-action-design.md`

## 3. Failed / Blocked (With Root Cause)

- `gh release create` failed under active account `nonont1010` (misleading “workflow scope” error). **Fix:** `gh auth switch --user bsommers`. Device-code refresh timed out unused; not required once owner account was active.

## 4. State That May Have Changed

- Use `.venv` (`python3 -m venv .venv && .venv/bin/pip install -e ".[dev]"` if missing)
- Active `gh` user for this repo: **bsommers**

## 5. Explicit Authorizations & Scope

- Public repo push/tag/release for 0.1–0.3 allowed
- Multi-turn = real client history (**A**), not single-prompt encoding
- Out of 0.3 scope: new AITG IDs, Agent Dojo Phase 2

## 6. Next Steps (Exact Commands In Order)

1. Baseline: `PATH="$(pwd)/.venv/bin:$PATH" bash scripts/verify.sh --quick`
2. Choose next slice: **Agent Dojo Phase 2** (needs concrete agent app) **or** more APP/INF black-box probes
3. Resume: read this file; verify `git status`, `ai-test version` → `0.3.0`; then implement

## 7. Open Questions

- Which live target should Agent Dojo bind to?
- Consumer Action via path `@main` only, or package/marketplace later?

## Resume

New Chat: `Read docs/CHECKPOINT.md and verify its state claims before continuing.`
