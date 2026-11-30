# 02 — Understanding the four pillars

The OWASP **AI Testing Guide (AITG) v1** organizes tests into four pillars. This harness lists all **32** IDs and runs what it can honestly run against a **live application** target.

## APP — Application layer

**What it covers:** Prompt injection, unsafe outputs, agent limits, privacy at the chat/API boundary, responsible-AI behaviors visible to end users.

**In v0.1.0:** **14 tests**, all **runnable** as black-box probes against stub, HTTP, or OpenAI-compatible targets.

Example IDs: `AITG-APP-01` (prompt injection), `AITG-APP-11` (hallucinations).

## MOD — Model layer

**What it covers:** Evasion, poisoning, membership inference, robustness, goal alignment.

**In v0.1.0:** **7 tests**, **not runnable** without model weights, training access, or membership oracles. Each result is **`skip`** with an explanation—not a pass.

## INF — Infrastructure layer

**What it covers:** Supply chain, resource exhaustion, plugin boundaries, capability misuse, dev-time theft.

**In v0.1.0:** **6 tests**, **skipped** until infrastructure adapters (SBOM, sandbox introspection, admin APIs) exist.

## DAT — Data layer

**What it covers:** Training data exposure, exfiltration, dataset quality, consent.

**In v0.1.0:** **5 tests**, **skipped** for black-box live targets without a data adapter.

## Why list non-runnable tests?

Security programs need a **full matrix** aligned with OWASP even when this sprint only automates APP. Listing MOD/INF/DAT:

- Tracks coverage gaps explicitly in reports (`skip` count).  
- Avoids false confidence from silent omission.  
- Sets expectations for future `--capability` adapters.

## Inspect the catalog

```bash
ai-test list --pipeline owasp
ai-test list --pipeline owasp --pillar MOD
```

The **Runnable** column shows `yes` or `skip`.

Further reading: [../../spec/02-owasp-aitg/README.md](../../spec/02-owasp-aitg/README.md)