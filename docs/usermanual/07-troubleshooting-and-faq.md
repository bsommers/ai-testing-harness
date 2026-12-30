# 07 — Troubleshooting and FAQ

## Doctor shows 32/32 but run fails

- **stub**: APP probes should complete; check `ai-test report` messages.  
- **live**: verify URL, auth headers in target JSON, and network. Connection issues exit **1** with `target error`.

## Exit code 2

Validation problem: bad `--pillar`, unknown `--pipeline`, malformed target JSON, invalid report path. Read the red `error` line from the CLI.

## Exit code 1 after run

At least one **fail** or **error** in the summary. Skips alone still exit **0**.

## `init` says file exists

Run with `--force` to overwrite, or delete the file manually.

## Agent Dojo not installed

Expected for core-only install. `list` and `doctor` still work. Install `ai-testing[agentdojo]` before expecting full `run` behavior.

## MOD/INF/DAT skip — is that broken?

No. APP-01..14 and INF-02/03/04 run as black-box probes. MOD, DAT, and INF-01/05/06 skip with typed reasons until the matching adapter exists. Run with `--pillar APP` if you only care about live application tests.

## Flaky LLM results

Use `--repeats` and treat intermittent fails as product risk. The harness does not auto-retry passes.

## verify.sh fails

```bash
scripts/verify.sh --report
cat target/verify/<stage>/fail.txt
```

Quick gate: `scripts/verify.sh --quick`

## FAQ

**Q: Is there an HTTP API for the harness?**  
A: No. Use the CLI or import the Python pipeline API.

**Q: Can I run without installing the package?**  
A: Use `pip install -e .` so `ai-test` and imports resolve.

**Q: Where is the OWASP source of truth?**  
A: Catalog ids align with OWASP AITG v1; see [spec/02-owasp-aitg/README.md](../../spec/02-owasp-aitg/README.md).

**Q: How do I point Cursor/Copilot at this repo?**  
A: See [AGENTS.md](../../AGENTS.md).