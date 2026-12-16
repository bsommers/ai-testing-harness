# Agent briefing — ai-testing

Short context for coding agents working in this repository.

## Commands

```bash
pip install -e ".[dev]"
scripts/verify.sh --quick          # lint, smoke, unit
ai-test doctor && ai-test list
ai-test run --pipeline owasp --target stub --profile smoke
```

CLI subcommands (v0.5.0): `version`, `doctor`, `list`, `init`, `run`, `report`, `compare` — flags in `src/ai_testing/surfaces/cli.py`. Profiles: `smoke|app|security|full`. Multi-turn via `TargetClient.send_messages`. Composite Action: `.github/actions/ai-test-security`. Do not invent flags.

## Architecture map

| Area | Path |
|------|------|
| CLI | `src/ai_testing/surfaces/cli.py` |
| Contracts | `docs/contracts/core.md` |
| OWASP catalog + APP probes | `src/ai_testing/pipelines/owasp/` |
| Agent Dojo | `src/ai_testing/pipelines/agentdojo/` |
| Targets client | `src/ai_testing/targets/` |
| Tests | `tests/{smoke,unit,integration,system,security,torture}/` |
| Verify gate | `scripts/verify.sh` → `target/verify/` |

## Pipelines

- `owasp` — 32 AITG tests; APP (multi-turn 01–14) + INF-02/03/04 runnable; INF-01/05/06 + MOD/DAT explicit skip
- `agentdojo` — optional; wraps `examples/office_agent` → `evals/agentdojo/` `custom_app` suite

## Constraints

- Do not commit secrets; use `.env` (see `.env.example`)
- Skips are not passes
- v1 surfaces: CLI + Python core only (no HTTP API / MCP / GUI)
- Specs: `spec/01-agent-dojo.md`, `spec/02-owasp-aitg/README.md`
- Plan: `docs/plans/2026-11-29-ai-testing-framework.md`

## Docs for humans

Start at `docs/README.md` or `README.md`.