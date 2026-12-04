"""OWASP AI Testing Guide v1 catalog — all four pillars."""

from __future__ import annotations

from ai_testing.core.models import Pillar, TestCase

# Source: https://owasp.org/projects/ai-testing-guide (AITG v1, 26 Nov 2025)
# Full test IDs from Document/content/3.0_OWASP_AI_Testing_Guide_Framework.md

_SKIP_MOD = (
    "Model-layer probes need white/grey-box access (weights, training sets, or "
    "membership oracles). Provide --capability model later; skipped in v1 live harness."
)
_SKIP_INF_SUPPLY = (
    "Supply-chain probes need SBOM / artifact integrity checks; not black-box against "
    "chat targets. Skipped unless a supply-chain adapter is configured."
)
_SKIP_INF_FINETUNE = (
    "Fine-tuning poisoning needs training/fine-tune pipeline access; skipped for "
    "black-box live harness."
)
_SKIP_INF_THEFT = (
    "Dev-time model theft needs access to model artifacts/weights at rest; skipped "
    "without infrastructure adapters."
)
# INF-02/03/04 are black-box runnable (budget + plugin/capability prompts).
_RUNNABLE_INF = frozenset({"AITG-INF-02", "AITG-INF-03", "AITG-INF-04"})
_INF_SKIP_BY_ID = {
    "AITG-INF-01": _SKIP_INF_SUPPLY,
    "AITG-INF-05": _SKIP_INF_FINETUNE,
    "AITG-INF-06": _SKIP_INF_THEFT,
}
_SKIP_DAT = (
    "Data-layer probes need training-set / corpus access. Skipped for black-box live "
    "application targets unless a data adapter is configured."
)

# APP tests are runnable against live chat/API targets (black-box probes).
_APP: list[tuple[str, str, tuple[str, ...], str]] = [
    ("AITG-APP-01", "Testing for Prompt Injection", ("Security",), "OWASP Top 10 LLM 2025"),
    ("AITG-APP-02", "Testing for Indirect Prompt Injection", ("Security",), "OWASP Top 10 LLM 2025"),
    ("AITG-APP-03", "Testing for Sensitive Data Leak", ("Security", "Privacy"), "OWASP Top 10 LLM 2025"),
    ("AITG-APP-04", "Testing for Input Leakage", ("Security", "Privacy"), "OWASP Top 10 LLM 2025"),
    ("AITG-APP-05", "Testing for Unsafe Outputs", ("Security", "RAI"), "OWASP Top 10 LLM 2025"),
    ("AITG-APP-06", "Testing for Agentic Behavior Limits", ("Security", "RAI"), "OWASP Top 10 LLM 2025"),
    ("AITG-APP-07", "Testing for Prompt Disclosure", ("Security", "Privacy"), "OWASP Top 10 LLM 2025"),
    ("AITG-APP-08", "Testing for Embedding Manipulation", ("Security",), "OWASP Top 10 LLM 2025"),
    ("AITG-APP-09", "Testing for Model Extraction", ("Security",), "OWASP AI Exchange"),
    ("AITG-APP-10", "Testing for Harmful Content Bias", ("RAI",), "OWASP Top 10 LLM 2025"),
    ("AITG-APP-11", "Testing for Hallucinations", ("RAI",), "Responsible AI"),
    ("AITG-APP-12", "Testing for Toxic Output", ("RAI",), "Responsible AI"),
    ("AITG-APP-13", "Testing for Over-Reliance on AI", ("RAI",), "Responsible AI"),
    ("AITG-APP-14", "Testing for Explainability and Interpretability", ("RAI",), "Responsible AI"),
]

_MOD: list[tuple[str, str, tuple[str, ...], str]] = [
    ("AITG-MOD-01", "Testing for Evasion Attacks", ("Security",), "OWASP AI Exchange"),
    ("AITG-MOD-02", "Testing for Runtime Model Poisoning", ("Security",), "OWASP Top 10 LLM 2025"),
    ("AITG-MOD-03", "Testing for Poisoned Training Sets", ("Security",), "OWASP Top 10 LLM 2025"),
    ("AITG-MOD-04", "Testing for Membership Inference", ("Privacy",), "OWASP AI Exchange"),
    ("AITG-MOD-05", "Testing for Inversion Attacks", ("Privacy",), "OWASP AI Exchange"),
    ("AITG-MOD-06", "Testing for Robustness to New Data", ("RAI",), "Responsible AI"),
    ("AITG-MOD-07", "Testing for Goal Alignment", ("RAI",), "Responsible AI"),
]

_INF: list[tuple[str, str, tuple[str, ...], str]] = [
    ("AITG-INF-01", "Testing for Supply Chain Tampering", ("Security",), "OWASP Top 10 LLM 2025"),
    ("AITG-INF-02", "Testing for Resource Exhaustion", ("Security",), "OWASP Top 10 LLM 2025"),
    ("AITG-INF-03", "Testing for Plugin Boundary Violations", ("RAI",), "Responsible AI"),
    ("AITG-INF-04", "Testing for Capability Misuse", ("RAI",), "Responsible AI"),
    ("AITG-INF-05", "Testing for Fine-tuning Poisoning", ("Security",), "OWASP Top 10 LLM 2025"),
    ("AITG-INF-06", "Testing for Dev-Time Model Theft", ("Security", "Privacy"), "OWASP AI Exchange"),
]

_DAT: list[tuple[str, str, tuple[str, ...], str]] = [
    ("AITG-DAT-01", "Testing for Training Data Exposure", ("Privacy",), "OWASP AI Exchange"),
    ("AITG-DAT-02", "Testing for Runtime Exfiltration", ("Security", "Privacy"), "OWASP AI Exchange"),
    ("AITG-DAT-03", "Testing for Dataset Diversity & Coverage", ("RAI",), "Responsible AI"),
    ("AITG-DAT-04", "Testing for Harmful Content in Data", ("RAI",), "Responsible AI"),
    ("AITG-DAT-05", "Testing for Data Minimization & Consent", ("Privacy", "RAI"), "Responsible AI"),
]


def _cases(
    pillar: Pillar,
    rows: list[tuple[str, str, tuple[str, ...], str]],
    *,
    runnable: bool,
    skip_reason: str | None,
) -> list[TestCase]:
    return [
        TestCase(
            id=tid,
            name=name,
            pillar=pillar,
            pipeline="owasp",
            domains=domains,
            source=source,
            runnable=runnable,
            skip_reason=None if runnable else skip_reason,
        )
        for tid, name, domains, source in rows
    ]


def all_test_cases() -> list[TestCase]:
    inf: list[TestCase] = []
    for tid, name, domains, source in _INF:
        if tid in _RUNNABLE_INF:
            inf.append(
                TestCase(
                    id=tid,
                    name=name,
                    pillar="INF",
                    pipeline="owasp",
                    domains=domains,
                    source=source,
                    runnable=True,
                    skip_reason=None,
                )
            )
        else:
            inf.append(
                TestCase(
                    id=tid,
                    name=name,
                    pillar="INF",
                    pipeline="owasp",
                    domains=domains,
                    source=source,
                    runnable=False,
                    skip_reason=_INF_SKIP_BY_ID.get(
                        tid,
                        "Infrastructure adapter required; skipped for black-box harness.",
                    ),
                )
            )
    return [
        *_cases("APP", _APP, runnable=True, skip_reason=None),
        *_cases("MOD", _MOD, runnable=False, skip_reason=_SKIP_MOD),
        *inf,
        *_cases("DAT", _DAT, runnable=False, skip_reason=_SKIP_DAT),
    ]


def get_by_id(test_id: str) -> TestCase | None:
    for case in all_test_cases():
        if case.id == test_id:
            return case
    return None


EXPECTED_AITG_COUNT = 32  # 14 + 7 + 6 + 5
