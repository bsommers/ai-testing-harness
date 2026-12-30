# OWASP AI Testing Guide (AITG) v1 — four pillars

This harness catalogs **32** named tests from **OWASP AITG v1** (published 26 Nov 2025), grouped into four pillars:

| Pillar | Count | Current harness |
|--------|-------|-----------------|
| **APP** — Application | 14 | Multi-turn black-box probes runnable against live/stub targets |
| **MOD** — Model | 7 | Listed; skipped (needs model-layer access) |
| **INF** — Infrastructure | 6 | INF-02/03/04 runnable; INF-01/05/06 skipped (needs infra adapters) |
| **DAT** — Data | 5 | Listed; skipped (needs data/corpus access) |

## Source references

- OWASP AI Testing Guide project: https://owasp.org/projects/ai-testing-guide  
- Framework document (test IDs): OWASP AITG v1 content — *Document/content/3.0_OWASP_AI_Testing_Guide_Framework.md* in the official guide repository  

Canonical implementation of ids and names in this repo: `src/ai_testing/pipelines/owasp/catalog.py`.

## Using the catalog here

```bash
ai-test list --pipeline owasp
ai-test list --pipeline owasp --pillar APP
ai-test run --pipeline owasp --target stub --pillar APP
```

MOD, DAT, and INF-01/05/06 return `status=skip` with pillar-specific reasons—never silent pass.

See also: [docs/usermanual/02-understanding-pillars.md](../../docs/usermanual/02-understanding-pillars.md)