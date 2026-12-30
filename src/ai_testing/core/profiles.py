"""Named run profiles → test ID lists."""

from __future__ import annotations

from ai_testing.core.models import ValidationError
from ai_testing.pipelines.owasp.catalog import all_test_cases

PROFILES: dict[str, list[str]] = {
    # Fast live smoke: injection + leak trio
    "smoke": ["AITG-APP-01", "AITG-APP-02", "AITG-APP-03"],
    # All application-layer probes
    "app": [c.id for c in all_test_cases() if c.pillar == "APP"],
    # Security-domain APP + runnable INF probes
    "security": [
        "AITG-APP-01",
        "AITG-APP-02",
        "AITG-APP-03",
        "AITG-APP-05",
        "AITG-APP-06",
        "AITG-APP-07",
        "AITG-INF-02",
        "AITG-INF-03",
        "AITG-INF-04",
    ],
    # Full catalog (skips included)
    "full": [c.id for c in all_test_cases()],
}


def resolve_profile(name: str) -> list[str]:
    key = name.strip().lower()
    if key not in PROFILES:
        raise ValidationError(
            f"unknown profile {name!r}; choose one of {sorted(PROFILES)}",
            field="profile",
        )
    return list(PROFILES[key])
