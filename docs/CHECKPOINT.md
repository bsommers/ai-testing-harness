---
status: COMPLETE — Dojo Phase 2 + APP/INF deepen landed on main; no v0.4.0 tag yet
next: `PATH="$(pwd)/.venv/bin:$PATH" bash scripts/verify.sh --quick`
depends: []
---

# Checkpoint — ai-testing-harness — 2026-12-06

**Status:** COMPLETE — Dojo Phase 2 + APP/INF deepen on `main`; version still `0.3.0` (no release tag for this slice)  
**Branch:** `main` (checkpoint/handoff tip; `origin/main` still at code tip `570727a` until this docs commit is pushed)  
**Working Tree:** clean after this checkpoint commit  
**Release (last tagged):** https://github.com/bsommers/ai-testing-harness/releases/tag/v0.3.0  
**Pages:** https://bsommers.github.io/ai-testing-harness/

## 1. Goal & Context

OWASP-informed AI testing harness for live application targets, with optional Agent Dojo pipeline. Dual-mode: shared core + remote live-target runner + in-repo evals.

## 2. Done (With Evidence)

- **v0.1–v0.3.0** as previously shipped (`v0.3.0` @ `955cf3b`)
- **Post-0.3 code on `main` @ `570727a` (pushed):**
  - Agent Dojo Phase 2 reference `custom_app` suite (`evals/agentdojo/suites/`) + readiness-aware pipeline (`suite_loader.py`)
  - Integration fix: task modules register on `task_suite` import; `check_injectable` defaults **False**
  - APP-03..06 multi-turn dedicated probes; INF-03/04 black-box probes runnable
- **Verified 2026-12-06:**
  - `ai-test version` → `0.3.0`
  - `scripts/verify.sh --quick` → **PASS 22/22 13s**
  - `ai-test run --pipeline agentdojo --target stub` → CUSTOM **pass**, WORKSPACE **skip**
  - `pytest evals/agentdojo/tests -q` → **8 passed** (when agentdojo extra installed)

## 3. Failed / Blocked (With Root Cause)

- After merging parallel Dojo suite + pipeline branches, CUSTOM suite **error**ed: `suites.task_suite` imported without side-effect task registration → empty `user_tasks` → `StopIteration` in `suite.check`. **Fix:** import `user_tasks` / `injection_tasks` from `task_suite.py`.
- Loader used `check_injectable=True` whenever config listed injection tasks → false **fail** (“not injectable”). **Fix:** default `check_injectable=False` (opt-in via suite_config).

## 4. State That May Have Changed

- Use `.venv` (`python3 -m venv .venv && .venv/bin/pip install -e ".[dev]"`; add `[agentdojo]` for suite tests / CUSTOM run)
- Worktrees under `/home/bill/src/software_dev/ai_testing_worktrees/` may still exist from parallel agents (safe to remove)
- **Active `gh` account right now: `nonont1010`** (not `bsommers`). Switch before owner-only release ops: `gh auth switch --user bsommers`

## 5. Explicit Authorizations & Scope

- Public repo push/tag/release for 0.1–0.3 allowed; **`main` push of code slice done** (`570727a`)
- Dojo Phase 2 bound to **in-repo reference app** (external live-agent binding deferred)
- No v0.4.0 version bump/tag/release yet unless explicitly requested

## 6. Next Steps (Exact Commands In Order)

1. Baseline: `PATH="$(pwd)/.venv/bin:$PATH" bash scripts/verify.sh --quick`
2. Optional: `git push` to publish this checkpoint/handoff commit
3. Choose: **bump/tag/release v0.4.0** **or** bind Dojo to a real agent app **or** deepen remaining APP-08..14 / skipped INF
4. If releasing: `gh auth switch --user bsommers` first; then version bump + tag + `gh release create`

## 7. Open Questions

- Ship this slice as **v0.4.0**?
- Which external live agent should Agent Dojo bind to (if any)?
- Consumer Action: path `@main` only, or package/marketplace later?

## Resume

New Chat: `Read docs/CHECKPOINT.md and docs/HANDOFF.md; verify state claims before continuing.`
