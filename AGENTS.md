# Agent briefing — ai-testing

Short context for coding agents working in this repository.

## Commands

```bash
pip install -e ".[dev]"
scripts/verify.sh --quick          # lint, smoke, unit
ai-test doctor && ai-test list
ai-test run --pipeline owasp --target stub --pillar APP
```

CLI subcommands (v0.1.0 only): `version`, `doctor`, `list`, `init`, `report`, `run` — flags defined in `src/ai_testing/surfaces/cli.py`. Do not invent flags.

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

- `owasp` — 32 AITG tests; only APP runnable against live/stub targets in v0.1.0
- `agentdojo` — optional; `ai-test init agentdojo` → `evals/agentdojo/`

## Constraints

- Do not commit secrets; use `.env` (see `.env.example`)
- Skips are not passes
- v1 surfaces: CLI + Python core only (no HTTP API / MCP / GUI)
- Specs: `spec/01-agent-dojo.md`, `spec/02-owasp-aitg/README.md`
- Plan: `docs/plans/2026-11-29-ai-testing-framework.md`

## Docs for humans

Start at `docs/README.md` or `README.md`.