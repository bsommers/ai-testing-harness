# Evidence

Provenance for claims made by this harness.

## Catalog

| Claim | Evidence |
|-------|----------|
| 32 OWASP AITG v1 tests | `src/ai_testing/pipelines/owasp/catalog.py` · [OWASP AITG Framework ch.3](https://github.com/OWASP/www-project-ai-testing-guide/blob/main/Document/content/3.0_OWASP_AI_Testing_Guide_Framework.md) |
| APP-01..14 probes runnable (multi-turn) | `src/ai_testing/pipelines/owasp/probes.py` · `tests/system/test_multiturn_probes.py` · `tests/unit/test_app_08_14_probes.py` |
| INF-02 budget probe runnable | `probe_resource_exhaustion` · `tests/system/test_inf02_budget.py` |
| Security profile includes INF-02/03/04 | `src/ai_testing/core/profiles.py` · `tests/unit/test_profiles.py` · `tests/system/test_security_profile.py` |
| INF-03 plugin-boundary probe runnable | `probe_plugin_boundary` · `tests/system/test_inf03_plugin_boundary.py` |
| INF-04 capability-misuse probe runnable | `probe_capability_misuse` · `tests/system/test_inf04_capability_misuse.py` |
| MOD/DAT and INF-01/05/06 skips are explicit | `tests/unit/test_pillar_skip.py` — skip ≠ pass |
| Reports redact secrets | `src/ai_testing/core/redact.py` · `tests/unit/test_redact.py` |
| Pages assets resolve | `tests/smoke/test_pages_links.py` |

## Verification snapshot

Re-run locally (do not trust a pasted number forever):

```bash
scripts/verify.sh --tier smoke,unit,integration,system,security,torture
```

## Agent Dojo

Optional path documented in `spec/01-agent-dojo.md`. Scaffold via `ai-test init agentdojo`; runtime requires `pip install 'ai-testing[agentdojo]'`.
