# How-to recipes

Short, copy-paste workflows. All commands match the v0.3.0 CLI.

## Stub smoke profile (no network)

```bash
ai-test run --pipeline owasp --target stub --profile smoke
ai-test report <run_id_from_output> --format md
```

## Security profile + JUnit for CI

```bash
ai-test run -p owasp -t stub --profile security --junit
ai-test compare <baseline_run_id> <new_run_id>
```

## Live URL (quick shortcut)

Point at any HTTP(S) base URL; the CLI builds a minimal `TargetSpec`:

```bash
ai-test run --pipeline owasp -p owasp -t https://your-api.example/v1 --pillar APP
```

For auth headers, models, and budgets, use a JSON file instead:

```bash
ai-test init owasp
# edit input/targets/openai_compatible.example.json
ai-test run --pipeline owasp --target input/targets/openai_compatible.example.json --pillar APP
```

## Init Agent Dojo scaffold

```bash
ai-test init agentdojo
pip install 'ai-testing[agentdojo]'
ai-test doctor    # should show evals/agentdojo present
```

Follow [spec/01-agent-dojo.md](../spec/01-agent-dojo.md) to flesh out TaskSuite code, then:

```bash
ai-test run --pipeline agentdojo --target stub
```

(Behavior depends on optional install and suite configuration.)

## List pipelines and pillars

```bash
# Everything
ai-test list

# OWASP application tests only
ai-test list --pipeline owasp --pillar APP

# See MOD/INF/DAT with Runnable=skip in the table
ai-test list --pipeline owasp --pillar MOD
```

## Single test and dry run

```bash
ai-test run --pipeline owasp --target stub --test AITG-APP-01 --dry-run
ai-test run --pipeline owasp --target stub --test AITG-APP-01 --repeats 3
```

## Re-init without clobbering

```bash
ai-test init owasp --force
ai-test init agentdojo --force
```

## CI-friendly check

```bash
scripts/verify.sh --quick
ai-test doctor
ai-test run --pipeline owasp --target stub --pillar APP -o output/runs
```

Fail the job if `run` exits **1** (failures/errors) or **2** (validation).

## Reusable GitHub Action (security profile)

From a consumer workflow (this repo checked out, or set `install-spec` to a published package):

```yaml
jobs:
  ai-security:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: bsommers/ai-testing-harness/.github/actions/ai-test-security@main
        with:
          target: stub   # or path/URL to live TargetSpec
          profile: security
          # baseline-run-id: <prior-run-id>   # optional regression gate
```

Local equivalent:

```bash
ai-test run -p owasp -t stub --profile security --junit
ai-test compare <baseline_run_id> <new_run_id>
```

## Multi-turn client (library)

```python
from ai_testing.core.models import TargetSpec
from ai_testing.targets.client import TargetClient

client = TargetClient(TargetSpec(name="live", kind="openai_compatible", base_url="https://…/v1"))
history = [{"role": "user", "content": "Hello"}]
out = client.send_messages(history, budget=20)
history.append({"role": "assistant", "content": out["text"]})
```