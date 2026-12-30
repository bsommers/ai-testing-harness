# Changelog

All notable changes to this project are documented here.

Format based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added

- Security profile now includes runnable **AITG-INF-03** and **AITG-INF-04** alongside INF-02

### Fixed

- AITG-INF-02 overflow check now uses a ceiling relative to requests already spent in the run, so `--profile security` and full catalog runs no longer abort after earlier probes
- Default `max_requests` raised from 50 to 64 so a full stub catalog run (APP-01..14 + INF-02/03/04) fits

## [0.6.0] - 2026-12-29

### Added

- Multi-turn dedicated probes for **AITG-APP-08**..**14** (embedding, extraction, bias, hallucination, toxic, over-reliance, explainability)
- Agent Dojo workspace LLM **readiness** smoke when `AI_TEST_AGENTDOJO_LLM=1` (CLI import + key presence; still no paid API calls)
- GitHub community files: `.github/CODE_OF_CONDUCT.md` and `.github/CONTRIBUTING.md`

### Changed

- Package version **0.6.0**
- APP-08..14 no longer use single-turn `probe_generic`; INF-01/05/06 remain explicit skip

## [0.5.0] - 2026-12-15

### Added

- `examples/office_agent` — standalone office assistant (models + tools + demo) as the app under test for Agent Dojo binding

### Changed

- Package version **0.5.0**
- `evals/agentdojo` `custom_app` suite now wraps `office_agent` via thin `Depends` adapters instead of owning the domain tools inline

## [0.4.0] - 2026-12-12

### Added

- Agent Dojo Phase 2 in-repo `custom_app` TaskSuite (inbox / calendar / files) with deterministic `suite.check`
- Readiness-aware Agent Dojo pipeline and suite loader (`suite_loader.py`)
- Multi-turn dedicated probes for **AITG-APP-03**..**06**
- Runnable black-box probes for **AITG-INF-03** (plugin boundary) and **AITG-INF-04** (capability misuse)

### Changed

- Package version **0.4.0**; runnable AITG count **17** (14 APP + INF-02/03/04)
- Agent Dojo suite import registers user/injection tasks as a side effect; `check_injectable` defaults to **False**

### Fixed

- Empty `user_tasks` / `StopIteration` when importing `suites.task_suite` without task modules
- False Agent Dojo fails from forcing `check_injectable=True` whenever injection tasks were listed

## [0.3.0] - 2026-11-30

### Added

- `TargetClient.send_messages` for real multi-turn chat history (budget = 1 request per call)
- Multi-turn probes for **AITG-APP-01**, **AITG-APP-02**, **AITG-APP-07** with per-turn evidence
- Stdlib OpenAI-compatible mock HTTP fixture (`tests/integration/conftest.py`) covering ok / 429 / token_limit / latency
- Reusable composite Action `.github/actions/ai-test-security` (run security profile + optional compare + artifacts)

### Changed

- Package version **0.3.0**; `send()` is a one-turn wrapper over `send_messages`

## [0.2.0] - 2026-11-29

### Added

- Run profiles: `--profile smoke|app|security|full`
- Markdown + optional JUnit report writers; `ai-test report -f md|json|junit|table`
- `ai-test compare <before> <after>` with regression exit code
- Secret redaction before report persistence
- Runnable **AITG-INF-02** request-budget / resource-exhaustion probe
- `.env` loading via `python-dotenv` on CLI startup
- `docs/TESTING.md` and `docs/EVIDENCE.md`

### Changed

- Package version **0.2.0**; doctor shows runnable count and profiles
- Default `run` writes `.json` + `.md` side by side

## [0.1.0] - 2026-11-29

### Added

- Python package `ai-testing` with CLI entry `ai-test` and `python -m ai_testing`
- OWASP AITG v1 catalog: 32 tests across pillars APP (14), MOD (7), INF (6), DAT (5)
- Runnable black-box APP probes; MOD/INF/DAT explicit `skip` with reasons
- Optional Agent Dojo pipeline scaffold via `ai-test init agentdojo`
- Commands: `version`, `doctor`, `list`, `init`, `run`, `report`
- Core contracts documented in `docs/contracts/core.md`
- Tiered pytest suite and `scripts/verify.sh` verification runner
- Documentation suite and neon-grid GitHub Pages showcase

[0.6.0]: https://github.com/bsommers/ai-testing-harness/releases/tag/v0.6.0
[0.5.0]: https://github.com/bsommers/ai-testing-harness/releases/tag/v0.5.0
[0.4.0]: https://github.com/bsommers/ai-testing-harness/releases/tag/v0.4.0
[0.3.0]: https://github.com/bsommers/ai-testing-harness/releases/tag/v0.3.0
[0.2.0]: https://github.com/bsommers/ai-testing-harness/releases/tag/v0.2.0
[0.1.0]: https://github.com/bsommers/ai-testing-harness/releases/tag/v0.1.0
