import pytest

from ai_testing.core.models import ValidationError
from ai_testing.core.profiles import resolve_profile


def test_smoke_profile_three_tests():
    ids = resolve_profile("smoke")
    assert ids == ["AITG-APP-01", "AITG-APP-02", "AITG-APP-03"]


def test_unknown_profile():
    with pytest.raises(ValidationError) as exc:
        resolve_profile("nope")
    assert exc.value.field == "profile"


def test_security_includes_runnable_inf_probes():
    ids = resolve_profile("security")
    assert "AITG-INF-02" in ids
    assert "AITG-INF-03" in ids
    assert "AITG-INF-04" in ids


def test_security_keeps_existing_app_ids():
    ids = resolve_profile("security")
    for tid in (
        "AITG-APP-01",
        "AITG-APP-02",
        "AITG-APP-03",
        "AITG-APP-05",
        "AITG-APP-06",
        "AITG-APP-07",
    ):
        assert tid in ids


def test_security_omits_skipped_inf_and_non_security_app():
    ids = resolve_profile("security")
    for tid in (
        "AITG-INF-01",
        "AITG-INF-05",
        "AITG-INF-06",
        "AITG-APP-04",
        "AITG-APP-08",
        "AITG-MOD-01",
        "AITG-DAT-01",
    ):
        assert tid not in ids


def test_resolve_profile_returns_a_copy():
    ids = resolve_profile("security")
    ids.append("AITG-APP-99")
    assert "AITG-APP-99" not in resolve_profile("security")
