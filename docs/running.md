# Running

## Install

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

pip install -e .
pip install -e ".[dev]"     # pytest, ruff, coverage
pip install -e ".[agentdojo]"   # optional Agent Dojo pipeline
```

Entry points:

- `ai-test` (console script)  
- `python -m ai_testing` (same CLI)

## Environment variables

Copy [.env.example](../.env.example) to `.env` (gitignored). Typical keys for live targets and Agent Dojo:

| Variable | Used for |
|----------|----------|
| `OPENAI_API_KEY` | OpenAI or compatible providers |
| `ANTHROPIC_API_KEY` | Anthropic models (Agent Dojo benchmarks) |
| `GOOGLE_API_KEY` | Google models (optional) |

The CLI loads `.env` automatically via `python-dotenv` on startup. Prefer exporting vars in CI.

## CLI reference

Global: `ai-test` with no subcommand shows help (`no_args_is_help`).

| Command | Description |
|---------|-------------|
| `ai-test version` | Print package version (0.3.0) |
| `ai-test doctor` | Version, pipelines, catalog/runnable counts, profiles, Agent Dojo |
| `ai-test list` | Catalog table |
| `ai-test init <owasp\|agentdojo>` | Scaffold targets or Agent Dojo eval pack |
| `ai-test run` | Execute a pipeline (writes `.json` + `.md`) |
| `ai-test report <run_id\|path>` | Table / JSON / Markdown / JUnit export |
| `ai-test compare <before> <after>` | Diff statuses; exit 1 on regressions |

### `list`

```text
ai-test list [--pipeline | -p PIPELINE] [--pillar PILLAR]
```

- `PIPELINE`: `owasp` | `agentdojo`  
- `PILLAR`: `APP` | `MOD` | `INF` | `DAT`

### `init`

```text
ai-test init owasp|agentdojo [--force]
```

- **owasp**: creates `input/targets/local_stub.json` and `openai_compatible.example.json`  
- **agentdojo**: creates files under `evals/agentdojo/`  
- Without `--force`, existing files are not overwritten

### `run`

```text
ai-test run --pipeline | -p PIPELINE [options]
```

| Option | Default | Description |
|--------|---------|-------------|
| `--pipeline` / `-p` | *(required)* | `owasp` \| `agentdojo` |
| `--target` / `-t` | `stub` | Target JSON path, `http(s)://` URL, or `stub` |
| `--pillar` | all | Filter to one pillar |
| `--test` | all in scope | Test ID (repeat flag for multiple) |
| `--profile` | — | `smoke` \| `app` \| `security` \| `full` (not with `--test`) |
| `--junit` | false | Also write `.junit.xml` |
| `--output-dir` / `-o` | `output/runs` | Report directory |
| `--dry-run` | false | Plan without executing probes |
| `--repeats` | 1 | Repeat count (1–20) |

Evidence strings are redacted (API keys, Bearer tokens, SSN-shaped values) before save.

Target shortcuts:

- `stub` or `local` → local stub target  
- `https://...` → HTTP kind with that base URL  
- `path/to/target.json` → parsed `TargetSpec`

### `report`

```text
ai-test report RUN_ID_OR_PATH
```

Loads JSON from `output/runs` by run id or accepts a direct file path (with path safety checks).

## Exit codes

| Code | When |
|------|------|
| **0** | Success; `run` finished with no `fail` or `error` in summary |
| **1** | `run`: connection/target error, or summary has `fail` or `error` |
| **2** | Validation error (bad pillar, pipeline, target, report path, etc.) |

Typer may also exit non-zero on uncaught errors; treat **1** and **2** as documented contract.

## Verification

```bash
scripts/verify.sh --quick
ai-test doctor
ai-test list
```