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


def test_security_includes_inf02():
    assert "AITG-INF-02" in resolve_profile("security")
