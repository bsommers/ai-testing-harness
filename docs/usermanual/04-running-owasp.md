# 04 — Running the OWASP pipeline

## Discover tests

```bash
ai-test list --pipeline owasp
ai-test list -p owasp --pillar APP
```

## Full APP pillar

```bash
ai-test run --pipeline owasp --target stub --pillar APP
```

## All pillars (expect skips)

```bash
ai-test run --pipeline owasp --target stub
```

Summary will show a non-zero **skip** count for MOD, DAT, and INF-01/05/06.

## Filter by test id

Repeat `--test` for multiple ids:

```bash
ai-test run --pipeline owasp --target stub --test AITG-APP-01 --test AITG-APP-02
```

## Options

| Flag | Use |
|------|-----|
| `--dry-run` | Plan without calling the target |
| `--repeats N` | Re-run probes (1–20) for flake detection |
| `-o DIR` | Change report directory (default `output/runs`) |

## Interpret exit code

- **0** — no `fail` or `error` in summary (skips are OK).  
- **1** — at least one failure/error, or target connection problem.  
- **2** — invalid pillar, pipeline, or target.

## Report

```bash
ai-test report <run_id>
```

Or pass a path to the JSON file under `output/runs/`.