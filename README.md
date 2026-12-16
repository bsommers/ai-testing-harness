# ai-testing

[![Pages](https://img.shields.io/badge/GitHub%20Pages-showcase-00e5ff?style=flat-square)](https://bsommers.github.io/ai-testing-harness/)

<p align="center">
  <img src="docs/assets/logo.svg" alt="ai-testing hero banner" width="900">
</p>

**AI trustworthiness testing harness** for live application targets and optional in-repo agent security evaluation.

Version **0.5.0** · Python 3.10+ · CLI: `ai-test` or `python -m ai_testing` · Showcase: [GitHub Pages](https://bsommers.github.io/ai-testing-harness/)

## What it does

- **OWASP AITG pipeline** — catalogs all [32 tests](spec/02-owasp-aitg/README.md) across four pillars (APP / MOD / INF / DAT). Black-box APP probes (multi-turn for injection / disclosure / leak / limits) plus **INF-02/03/04** infrastructure probes; other MOD/INF/DAT cases list explicit **skip** reasons until adapters exist.
- **CI Action** — reusable [`.github/actions/ai-test-security`](.github/actions/ai-test-security/action.yml) runs `--profile security` with optional baseline compare.
- **Agent Dojo pipeline** (optional) — scaffold via `ai-test init agentdojo`; wraps [`examples/office_agent`](examples/office_agent/) into a `custom_app` suite with deterministic checks; install the `[agentdojo]` extra when ready. See [spec/01-agent-dojo.md](spec/01-agent-dojo.md).

## Repository layout

| Path | Purpose |
|------|---------|
| `src/ai_testing/` | Core models, pipelines, CLI |
| `docs/` | Architecture, running guides, user manual |
| `docs/contracts/core.md` | Canonical types and CLI contract |
| `spec/` | Integration specs (Agent Dojo, OWASP pointers) |
| `input/targets/` | Target JSON (from `ai-test init owasp`) |
| `output/runs/` | Saved run reports (default) |
| `examples/office_agent/` | Example app wrapped by Agent Dojo |
| `evals/agentdojo/` | Agent Dojo suite binding (after init) |
| `tests/` | Tiered pytest suite |
| `scripts/verify.sh` | Verification gate |

## Visual architecture

![TargetSpec → pipelines → RunReport across four pillars](docs/assets/examples/architecture-overview.svg)

Full documentation: **[docs/README.md](docs/README.md)** · Live showcase: **[docs/index.html](https://bsommers.github.io/ai-testing-harness/)**

## Quickstart

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

ai-test doctor
ai-test run --pipeline owasp --target stub --profile smoke
ai-test run -p owasp -t stub --profile security --junit
ai-test report <run_id> --format md
ai-test compare <before> <after>
```

For a live OpenAI-compatible endpoint, use a target file under `input/targets/` (see [docs/how-to.md](docs/how-to.md)) or pass an `https://` URL to `--target`.

## Four pillars (plain language)

| Pillar | Focus | v1 in this repo |
|--------|--------|-----------------|
| **APP** | Prompts, outputs, agent behavior at the application boundary | **Runnable** black-box probes |
| **MOD** | Model weights, training, membership attacks | Catalogued; **skip** (needs model access) |
| **INF** | Plugins, supply chain, sandbox | **INF-02** budget probe runnable; rest skip |
| **DAT** | Training data, corpus privacy | Catalogued; **skip** (needs data access) |

## License

Apache-2.0