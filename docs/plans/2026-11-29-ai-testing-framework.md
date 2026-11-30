# Implementation Plan: AI Testing Framework & Pipelines

## 1. Goal

Deliver a reusable AI trustworthiness testing harness that (a) runs an OWASP AI Testing Guide–informed pipeline across all four pillars against live application targets, and (b) optionally scaffolds/runs an Agent Dojo TaskSuite for in-repo agent security evaluation. Callers use one CLI (`ai-test`) for init, list, run, and report.

## 2. Motivation (Measured)

- Observed: empty repo; only `spec/01-agent-dojo.md`; no runnable eval path for live apps.
- Observed: OWASP AITG v1 (26 Nov 2025) publishes 32 named tests across APP/MOD/INF/DAT with no executable runner in this workspace.
- Expected: `ai-test list` shows all 32 AITG IDs; `ai-test run --pipeline owasp --pillar APP` produces structured JSON results; Agent Dojo remains opt-in (`ai-test init agentdojo`).

## 3. Architecture Changes

```
Current:   (empty) + spec/01-agent-dojo.md

Proposed:
  TargetSpec ──► PipelineRegistry ──► Runner ──► RunReport (JSON/MD)
                       │
          ┌────────────┼────────────┐
          ▼            ▼            ▼
     owasp (4 pillars) agentdojo   (future)
          │            │
     live HTTP/API   evals/agentdojo suite
```

## 4. Contracts & Schemas

See `docs/contracts/core.md` (canonical). Summary:

- `TargetSpec`, `TestCase`, `TestResult`, `Pillar`, `PipelineId`, `RunReport`
- `Pipeline.run(ctx) -> RunReport`
- CLI: `ai-test {init,list,run,report,doctor}`

## 5. Global Constraints

- Python 3.10+; package name `ai_testing`; CLI entry `ai-test`.
- Agent Dojo is **optional** (`[agentdojo]` extra); core + OWASP run without it.
- No secrets in repo; API keys via env / `.env` (gitignored).
- Non-executable pillars return `status=skip` with typed reason — never silent pass.
- All new tests under `tests/<tier>/`; gate via `scripts/verify.sh`.
- Surfaces for v1: Core + CLI + Discovery (help/docs). API/MCP deferred (exclusion table).

## 6. Pre-Build Exhaustive Test Matrix

| ID | Dimension | Scenario | Expected | Tier | File |
|---|---|---|---|---|---|
| TC-01 | Happy | `list` pipelines/pillars/tests | 2 pipelines; 4 pillars; 32 AITG IDs | smoke | `tests/smoke/test_cli_help.py` |
| TC-02 | Happy | Run mock APP prompt-injection probe | Result PASS/FAIL with AITG-APP-01 | system | `tests/system/test_owasp_app_run.py` |
| TC-03 | Happy | `init agentdojo` creates evals scaffold | Paths exist; dry-run OK | system | `tests/system/test_agentdojo_init.py` |
| TC-04 | Boundary | Empty target URL / blank pillar | ValidationError | unit | `tests/unit/test_contracts.py` |
| TC-05 | Boundary | Unknown pipeline / test id | Typed error exit 2 | unit | `tests/unit/test_registry.py` |
| TC-06 | Negative | Malformed target JSON | ValidationError field name | unit | `tests/unit/test_contracts.py` |
| TC-07 | Negative | Path traversal in report path | Rejected | security | `tests/security/test_paths.py` |
| TC-08 | Idempotency | Double `init agentdojo` | No overwrite without `--force` | integration | `tests/integration/test_init_idempotent.py` |
| TC-09 | Fault | Live target connection refused | Result ERROR, run continues | torture | `tests/torture/test_target_down.py` |
| TC-10 | Skip | MOD/INF/DAT without capability | status=skip + reason | unit | `tests/unit/test_pillar_skip.py` |
| TC-11 | Parity | Same run via CLI and core API | Identical report schema | system | `tests/system/test_surface_parity.py` |
| TC-12 | Ops | `--help` and doctor < 2s | smoke green | smoke | `tests/smoke/test_cli_help.py` |

## 7. Tasks

### Task 1: Core contracts + package scaffold
**Files:** `src/ai_testing/core/*`, `pyproject.toml`, `scripts/verify.sh`
**Produces:** Typed models + Pipeline protocol
- [ ] Failing tests TC-04, TC-05, TC-06
- [ ] Implement contracts
- [ ] `scripts/verify.sh --quick`

### Task 2: OWASP four-pillar registry + APP runners
**Files:** `src/ai_testing/pipelines/owasp/*`
**Produces:** Full AITG catalog; APP probes; skip for others
- [ ] Tests TC-01, TC-02, TC-10
- [ ] Implement catalog + runners
- [ ] `scripts/verify.sh --tier smoke,unit,system`

### Task 3: Agent Dojo optional pipeline
**Files:** `src/ai_testing/pipelines/agentdojo/*`, `evals/agentdojo/*`
**Produces:** `init` scaffold + run wrapper
- [ ] Tests TC-03, TC-08
- [ ] Implement without requiring agentdojo installed for list/doctor
- [ ] Verify

### Task 4: CLI surface + docs suite
**Files:** `src/ai_testing/surfaces/cli.py`, `docs/**`, `README.md`
**Produces:** Intuitive CLI + full user guide hub
- [ ] Tests TC-11, TC-12
- [ ] Docs per writing-user-guides
- [ ] Full `scripts/verify.sh --quick`

## 8. Threat & Failure Model

| Threat | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Token DoW against live LLM targets | High | High | Budget/rate limits in RunContext; doctor warns |
| Non-deterministic LLM flakiness | High | Med | Repeat count; never treat skip as pass |
| Secret leakage in reports | Med | High | Redact env-like strings; gitignore runs/ |
| Agent Dojo missing optional dep | Med | Low | Clear skip + install hint |
| Path traversal writing reports | Low | High | Resolve under output/ only |

## 9. Verification Plan

```bash
scripts/verify.sh --quick
scripts/verify.sh --tier smoke,unit,integration,system,security
ai-test doctor
ai-test list
```

Surface exclusions (v1): HTTP API, MCP, GUI keyboard/pointer — document in `docs/architecture.md`.
