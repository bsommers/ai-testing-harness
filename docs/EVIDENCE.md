# Evidence

Provenance for claims made by this harness.

## Catalog

| Claim | Evidence |
|-------|----------|
| 32 OWASP AITG v1 tests | `src/ai_testing/pipelines/owasp/catalog.py` · [OWASP AITG Framework ch.3](https://github.com/OWASP/www-project-ai-testing-guide/blob/main/Document/content/3.0_OWASP_AI_Testing_Guide_Framework.md) |
| APP probes runnable | `src/ai_testing/pipelines/owasp/probes.py` · `tests/system/test_owasp_app_run.py` |
| INF-02 budget probe runnable | `probe_resource_exhaustion` · `tests/system/test_inf02_budget.py` |
| MOD/INF/DAT skips are explicit | `tests/unit/test_pillar_skip.py` — skip ≠ pass |
| Reports redact secrets | `src/ai_testing/core/redact.py` · `tests/unit/test_redact.py` |
| Pages assets resolve | `tests/smoke/test_pages_links.py` |

## Verification snapshot

Re-run locally (do not trust a pasted number forever):

```bash
scripts/verify.sh --tier smoke,unit,integration,system,security,torture
```

## Agent Dojo

Optional path documented in `spec/01-agent-dojo.md`. Scaffold via `ai-test init agentdojo`; runtime requires `pip install 'ai-testing[agentdojo]'`.
