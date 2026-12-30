# Purpose

## Problem

Teams shipping LLM-powered applications need **repeatable trustworthiness checks** that align with community guidance (OWASP AI Testing Guide) without bolting on a separate product for every pillar. Model, infrastructure, and data tests often need access the production API caller does not have—yet those tests still belong in the catalog with honest status, not fake passes.

This repository is a **greenfield harness**: one CLI, structured JSON reports, and optional Agent Dojo for agentic indirect-injection scenarios.

## Tenets

1. **One front door** — `ai-test` for init, list, run, report, doctor, version.  
2. **Honest skips** — non-runnable tests return `status=skip` with a typed reason; skips never count as pass.  
3. **Live target first** — APP-layer black-box probes against HTTP / OpenAI-compatible APIs or a local stub.  
4. **Optional depth** — Agent Dojo is opt-in (`pip install 'ai-testing[agentdojo]'`).  
5. **No secrets in git** — keys via environment or `.env` (gitignored).  
6. **Verifiable** — `scripts/verify.sh` gates changes; reports live under `output/`.

## Threat model (harness scope)

| Concern | Handling |
|---------|----------|
| Token denial-of-wallet against live LLMs | `max_requests` on `TargetSpec`; budget in `RunContext` |
| Non-deterministic LLM answers | `--repeats`; failures surfaced in report, not hidden |
| Secret leakage in reports | Redact env-like strings in evidence (ongoing); keep `output/` gitignored |
| Path traversal when loading reports | Resolve paths under allowed roots only |
| Missing optional Agent Dojo | Doctor and list work; run may skip or error with install hint |

Out of scope for v1: exposing an HTTP API, MCP server, or GUI for the harness itself (see [architecture.md](architecture.md)).

## Success criteria (0.1.0)

- `ai-test list` shows **32** AITG IDs across **APP, MOD, INF, DAT**.  
- `ai-test run --pipeline owasp --pillar APP` produces a `RunReport` with pass/fail/error/skip counts.  
- MOD/DAT and INF-01/05/06 runs document **why** each test was skipped.  
- `ai-test init agentdojo` scaffolds `evals/agentdojo/` without requiring the package at init time.