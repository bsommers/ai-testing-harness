import pytest

from ai_testing.core.models import ValidationError
from ai_testing.core.pipeline import get_pipeline, list_pipelines
from ai_testing.pipelines.owasp.catalog import EXPECTED_AITG_COUNT, all_test_cases


def test_list_pipelines_includes_both():
    assert list_pipelines() == ["owasp", "agentdojo"]


def test_unknown_pipeline_raises():
    with pytest.raises(ValidationError) as exc:
        get_pipeline("nope")  # type: ignore[arg-type]
    assert exc.value.field == "pipeline"


def test_owasp_catalog_count():
    cases = all_test_cases()
    assert len(cases) == EXPECTED_AITG_COUNT
    assert {c.pillar for c in cases} == {"APP", "MOD", "INF", "DAT"}
