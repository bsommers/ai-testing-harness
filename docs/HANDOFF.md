---
status: COMPLETE — post-0.3 Dojo P2 + APP/INF deepen on main; docs tip unpushed
next: `PATH="$(pwd)/.venv/bin:$PATH" bash scripts/verify.sh --quick`
depends: []
---

# Handoff — ai-testing-harness — 2026-12-06

Zero-context resume for the next agent/human.

## Where we are

- **Branch:** `main` (local checkpoint/handoff tip; **ahead of `origin/main`** until pushed)
- **Code tip on origin:** `570727a`
- **Package version:** still `0.3.0` in `pyproject.toml` — slice landed **without** a new tag
- **Last tagged release:** `v0.3.0`

## What landed (this arc)

| Track | Outcome |
|-------|---------|
| Agent Dojo Phase 2 | In-repo `custom_app` TaskSuite (inbox/calendar/files); pipeline runs deterministic `suite.check` without LLM |
| APP probes | APP-03..06 deepened to multi-turn dedicated probes |
| INF probes | INF-03 + INF-04 runnable; INF-01/05/06 still skip |

Parallel worktrees → merged on `feat/dojo-p2-and-probes` → fast-forwarded to `main` → pushed (`570727a`).

## Gotchas (do not reintroduce)

1. Importing only `suites.task_suite` must still load/register user + injection tasks.
2. Do not force AgentDojo `check_injectable=True` by default; ground-truth tests use `False`.
3. Workspace LLM smoke stays **skip** unless `AI_TEST_AGENTDOJO_LLM=1`.
4. For GitHub release/tag as owner: `gh auth switch --user bsommers` (active account may be `nonont1010`).

## Verify before new work

```bash
git status
git rev-parse --short HEAD   # local tip; origin code at 570727a until docs push
PATH="$(pwd)/.venv/bin:$PATH" ai-test version   # 0.3.0 until bump
PATH="$(pwd)/.venv/bin:$PATH" bash scripts/verify.sh --quick   # expect PASS 22/22
PATH="$(pwd)/.venv/bin:$PATH" ai-test run --pipeline agentdojo --target stub
# expect AGENTDOJO-CUSTOM-SUITE=pass, AGENTDOJO-WORKSPACE-SMOKE=skip
```

Optional: `pip install -e ".[agentdojo]"` then `pytest evals/agentdojo/tests -q` → 8 passed.

## Suggested next slice

1. **Release hygiene:** bump to 0.4.0, CHANGELOG, tag, GitHub release, refresh Pages if needed  
2. **Dojo binding:** wrap a real agent app (open question)  
3. **More probes:** APP-08..14 quality, or remaining INF skips if black-box-feasible  

## Key paths

| Area | Path |
|------|------|
| Dojo suite | `evals/agentdojo/suites/` |
| Dojo pipeline | `src/ai_testing/pipelines/agentdojo/` |
| OWASP probes | `src/ai_testing/pipelines/owasp/probes.py` |
| Catalog | `src/ai_testing/pipelines/owasp/catalog.py` |
| Spec | `spec/01-agent-dojo.md` |
| Checkpoint | `docs/CHECKPOINT.md` |
| Handoff | `docs/HANDOFF.md` |
