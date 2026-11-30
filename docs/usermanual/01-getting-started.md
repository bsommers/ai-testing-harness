# 01 — Getting started

## What you need

- Python **3.10+**
- This repository cloned locally
- No API key required for the **stub** path

## Install

```bash
cd ai-testing
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

Confirm the CLI:

```bash
ai-test version
python -m ai_testing version
```

Both should print `0.1.0`.

## Health check

```bash
ai-test doctor
```

Expect:

- **version** 0.1.0  
- **pipelines** including `owasp` and `agentdojo`  
- **owasp catalog** `32/32` tests  
- **agentdojo extra** installed or “not installed (optional)”  
- **evals/agentdojo** yes/no with hint to run `ai-test init agentdojo`

## First run (stub)

```bash
ai-test init owasp
ai-test run --pipeline owasp --target stub --pillar APP
```

The command prints pass/fail/error/skip counts and saves a JSON report under `output/runs/`. Copy the `run_id` from the message line.

## View results

```bash
ai-test report YOUR_RUN_ID
```

## Next

- [02 — Understanding pillars](02-understanding-pillars.md)  
- [04 — Running OWASP](04-running-owasp.md)