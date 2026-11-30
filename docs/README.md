# Documentation

Navigation hub for the **ai-testing** harness (v0.3.0).

## Reading order (new users)

1. [purpose.md](purpose.md) — why this exists, tenets, threat model  
2. [architecture.md](architecture.md) — layers, pipelines, what is *not* in v1  
3. [running.md](running.md) — install, env vars, CLI reference, exit codes  
4. [how-to.md](how-to.md) — copy-paste recipes  
5. [TESTING.md](TESTING.md) — verify gate + probe profiles  
6. [EVIDENCE.md](EVIDENCE.md) — provenance for claims  
7. [usermanual/](usermanual/README.md) — step-by-step user guide (chapters 01–07)  
8. [contracts/core.md](contracts/core.md) — schemas and protocol (for integrators)  
9. [plans/2026-11-29-ai-testing-framework.md](plans/2026-11-29-ai-testing-framework.md) — implementation plan  

## Specs (outside `docs/`)

| Document | Topic |
|----------|--------|
| [../spec/01-agent-dojo.md](../spec/01-agent-dojo.md) | Agent Dojo integration |
| [../spec/02-owasp-aitg/README.md](../spec/02-owasp-aitg/README.md) | OWASP AITG v1 four pillars |

## By role

| Role | Start here |
|------|------------|
| Security engineer running live checks | [how-to.md](how-to.md) → [usermanual/04-running-owasp.md](usermanual/04-running-owasp.md) |
| Platform / SRE | [running.md](running.md), [usermanual/07-troubleshooting-and-faq.md](usermanual/07-troubleshooting-and-faq.md) |
| Agent / coding assistant | [../AGENTS.md](../AGENTS.md) |
| Contributor | [architecture.md](architecture.md), [contracts/core.md](contracts/core.md), `scripts/verify.sh` |

## Showcase site

Neon-grid GitHub Pages landing page: **[index.html](index.html)** (served at [bsommers.github.io/ai-testing-harness](https://bsommers.github.io/ai-testing-harness/)).

- In-page Markdown viewer (`assets/js/md-viewer.js`) with **Download raw .md**
- Capability explorer (CLI / pillars / pipelines)
- Architecture graphic: [assets/examples/architecture-overview.svg](assets/examples/architecture-overview.svg)

[← Back to Project README](../README.md)