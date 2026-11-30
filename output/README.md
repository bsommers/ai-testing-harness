# output/

Default directory for **run artifacts** from the CLI.

## `runs/` (default)

`ai-test run` writes JSON **RunReport** files here unless you pass `--output-dir` / `-o`.

```bash
ai-test report <run_id>
```

This tree is intended for local and CI use. Keep it gitignored; do not commit reports that may contain target URLs or probe evidence.

## Other

`scripts/verify.sh` writes verification output under `target/verify/` (repo root), not under `output/`.