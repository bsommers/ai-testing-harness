---
status: RELEASED v0.4.0; next = live Dojo binding
next: Pick external agent + wrap tools into evals/agentdojo TaskSuite
depends: []
---

# Handoff — ai-testing-harness — 2026-12-12

## Where we are

- **Branch:** `main`
- **Package / tag:** **0.4.0** / `v0.4.0`
- **Release:** https://github.com/bsommers/ai-testing-harness/releases/tag/v0.4.0

## What v0.4.0 includes

| Track | Outcome |
|-------|---------|
| Agent Dojo Phase 2 | In-repo `custom_app` TaskSuite + readiness-aware pipeline |
| APP probes | APP-03..06 multi-turn dedicated probes |
| INF probes | INF-03 + INF-04 runnable (INF-01/05/06 still skip) |

## Verify

```bash
PATH="$(pwd)/.venv/bin:$PATH" ai-test version   # 0.4.0
PATH="$(pwd)/.venv/bin:$PATH" bash scripts/verify.sh --quick   # expect PASS 22/22
PATH="$(pwd)/.venv/bin:$PATH" ai-test doctor   # 17 runnable
```

## Next slice: Dojo live binding

External live-application binding was deferred (see `docs/usermanual/05-agent-dojo.md`). Need:

1. Which agent app (repo / tools / state model)
2. Wrap 2–3 tools into `evals/agentdojo/` TaskSuite (or a new suite id)
3. UserTasks + InjectionTasks + ground-truth tests (TC-04..)

## Gotchas

1. Importing `suites.task_suite` must register user + injection tasks.
2. Default `check_injectable=False` (opt-in).
3. Release ops as owner: `gh auth switch --user bsommers`.

## Key paths

| Area | Path |
|------|------|
| Dojo suite | `evals/agentdojo/suites/` |
| Dojo pipeline | `src/ai_testing/pipelines/agentdojo/` |
| OWASP probes | `src/ai_testing/pipelines/owasp/probes.py` |
| Spec | `spec/01-agent-dojo.md` |
