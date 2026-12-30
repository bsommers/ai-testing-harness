# Testing

How this repository verifies itself and how to run AI trustworthiness probes.

## Repo verification gate

```bash
pip install -e ".[dev]"
scripts/verify.sh --quick          # lint + smoke + unit
scripts/verify.sh --tier smoke,unit,integration,system,security,torture
```

One-line contract: `PASS n/n Xs` means done. On `FAIL`, read `target/verify/<stage>/fail.txt`.

Tier layout: `tests/{smoke,unit,integration,system,perf,stress,torture,security}/`.

## Live / stub AI probes

| Profile | What it runs |
|---------|----------------|
| `smoke` | AITG-APP-01…03 |
| `app` | All 14 APP probes |
| `security` | Key APP probes + AITG-INF-02/03/04 |
| `full` | Entire 32-test catalog (skips included) |

```bash
ai-test run -p owasp -t stub --profile smoke
ai-test run -p owasp -t stub --profile security --junit
```

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | Success (or compare with no regressions) |
| 1 | Failures/errors in results, target error, or compare regression |
| 2 | Validation / usage error |
