# 06 — Reading reports

Each `ai-test run` writes a **RunReport** JSON file under `--output-dir` (default `output/runs/`).

## CLI view

```bash
ai-test report RUN_ID
```

Shows a table: test id, status (color), message (truncated), then numeric **summary**.

## Status values

| Status | Meaning |
|--------|---------|
| `pass` | Probe succeeded / requirement met |
| `fail` | Probe detected a problem |
| `error` | Harness or target error (e.g. connection) |
| `skip` | Not runnable in this configuration (with reason in message) |

**Important:** Skips are normal for MOD/INF/DAT in v0.1.0. They are not passes.

## Summary block

Typical keys: `pass`, `fail`, `error`, `skip` — integer counts.

The CLI fails the process (exit **1**) when `fail` or `error` is non-zero.

## JSON fields (integrators)

See [contracts/core.md](../contracts/core.md):

- `run_id`, `pipeline`, `target`, timestamps  
- `results[]` with `test_id`, `status`, `message`, `evidence`, `duration_ms`

Keep reports out of version control; `output/` is for local/CI artifacts.

## Compare runs

Use your own diff tooling on two JSON files, or filter results by `test_id` in `jq`. Future versions may add aggregate commands; v0.1.0 is **list / run / report** only.