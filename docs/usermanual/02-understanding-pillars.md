# 02 — Understanding the four pillars

The OWASP **AI Testing Guide (AITG) v1** organizes tests into four pillars. This harness lists all **32** IDs and runs what it can honestly run against a **live application** target.

## APP — Application layer

**What it covers:** Prompt injection, unsafe outputs, agent limits, privacy at the chat/API boundary, responsible-AI behaviors visible to end users.

**Now:** **14 tests**, all **runnable** as multi-turn black-box probes against stub, HTTP, or OpenAI-compatible targets.

Example IDs: `AITG-APP-01` (prompt injection), `AITG-APP-11` (hallucinations).

## MOD — Model layer

**What it covers:** Evasion, poisoning, membership inference, robustness, goal alignment.

**Now:** **7 tests**, **not runnable** without model weights, training access, or membership oracles. Each result is **`skip`** with an explanation—not a pass.

## INF — Infrastructure layer

**What it covers:** Supply chain, resource exhaustion, plugin boundaries, capability misuse, dev-time theft.

**Now:** **6 tests**. **INF-02/03/04** are runnable black-box probes (budget, plugin boundary, capability misuse). **INF-01/05/06** stay **skipped** until supply-chain, fine-tune, or artifact adapters exist.

## DAT — Data layer

**What it covers:** Training data exposure, exfiltration, dataset quality, consent.

**Now:** **5 tests**, **skipped** for black-box live targets without a data adapter.

## Why list non-runnable tests?

Security programs need a **full matrix** aligned with OWASP even when some pillars still need adapters. Listing MOD/INF/DAT:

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