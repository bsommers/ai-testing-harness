import pytest

from ai_testing.core.models import ValidationError
from ai_testing.core.report_io import load_report, resolve_output_dir


def test_reject_dotdot_output(tmp_path):
    with pytest.raises(ValidationError):
        resolve_output_dir("../../tmp", base=tmp_path)


def test_load_report_rejects_path_in_id(tmp_path):
    with pytest.raises(ValidationError):
        load_report("../secret", search_dir=str(tmp_path), base=tmp_path)
