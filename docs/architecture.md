# Architecture

## Layers

![Architecture overview](assets/examples/architecture-overview.svg)

```
TargetSpec  →  RunContext  →  Pipeline  →  RunReport  →  output/runs/*.json
                    │
        ┌───────────┴───────────┐
        ▼                       ▼
   owasp (AITG)            agentdojo (optional)
   4 pillars               evals/agentdojo/
```

| Layer | Location | Responsibility |
|-------|----------|----------------|
| **Core** | `src/ai_testing/core/` | `TargetSpec`, `TestCase`, `RunContext`, `RunReport`, registry |
| **Pipelines** | `src/ai_testing/pipelines/` | OWASP catalog + APP probes; Agent Dojo wrapper |
| **Targets** | `src/ai_testing/targets/` | HTTP / OpenAI-compatible client, local stub |
| **Surfaces** | `src/ai_testing/surfaces/cli.py` | Typer CLI (`ai-test`) |
| **Contracts** | `docs/contracts/core.md` | Canonical enums and CLI table |

## Pipelines

### OWASP (`--pipeline owasp`)

- **Catalog**: 32 tests from [OWASP AITG v1](../spec/02-owasp-aitg/README.md) — 14 APP, 7 MOD, 6 INF, 5 DAT.  
- **Execution**: APP tests (multi-turn **APP-01..14**) plus **AITG-INF-02/03/04** issue probes via the target client. INF-01/05/06 and MOD/DAT return `skip` with pillar-specific reasons (`src/ai_testing/pipelines/owasp/catalog.py`).  
- **Init**: `ai-test init owasp` writes `input/targets/local_stub.json` and an OpenAI-compatible example.

### Agent Dojo (`--pipeline agentdojo`)

- **Init**: `ai-test init agentdojo` creates eval scaffold under `evals/agentdojo/`.  
- **Dependency**: optional extra `ai-testing[agentdojo]`.  
- **Spec**: [spec/01-agent-dojo.md](../spec/01-agent-dojo.md).

## Data flow (run)

1. CLI parses `--target` (JSON path, `http(s)://` URL, or `stub`).  
2. Pipeline resolves test list (optional `--pillar`, repeatable `--test`).  
3. Each case produces a `TestResult` (`pass` | `fail` | `error` | `skip`).  
4. `save_report` writes JSON under `--output-dir` (default `output/runs`).  
5. CLI exit code reflects validation errors, target errors, or failed/error counts.

## Surface exclusion (v1)

| Surface | In v1? | Reason |
|---------|--------|--------|
| **CLI** | Yes | Primary user interface |
| **Python package API** | Yes | Import `get_pipeline`, models for parity tests |
| **HTTP API** | No | Deferred; CLI + core sufficient for live harness |
| **MCP** | No | Deferred |
| **GUI / keyboard** | No | Not applicable for this product |

## Directory conventions

| Path | Use |
|------|-----|
| `input/targets/*.json` | Target definitions |
| `output/runs/` | Run reports |
| `evals/agentdojo/` | Agent Dojo suite after init |
| `target/verify/` | `verify.sh` artifacts (gitignored) |