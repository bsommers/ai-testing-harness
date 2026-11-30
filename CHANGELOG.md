# Changelog

All notable changes to this project are documented here.

Format based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [0.1.0] - 2026-11-29

### Added

- Python package `ai-testing` v0.1.0 with CLI entry `ai-test` and `python -m ai_testing`
- OWASP AITG v1 catalog: 32 tests across pillars APP (14), MOD (7), INF (6), DAT (5)
- Runnable black-box APP probes; MOD/INF/DAT explicit `skip` with reasons
- Optional Agent Dojo pipeline scaffold via `ai-test init agentdojo`
- Commands: `version`, `doctor`, `list`, `init`, `run`, `report`
- Core contracts documented in `docs/contracts/core.md`
- Tiered pytest suite and `scripts/verify.sh` verification runner
- Documentation suite under `docs/` and root `README.md`

[0.1.0]: https://github.com/bsommers/ai-testing-harness/releases/tag/v0.1.0