import pytest
from pydantic import ValidationError as PydanticValidationError

from ai_testing.core.models import TargetSpec, ValidationError
from ai_testing.core.report_io import resolve_output_dir


def test_target_rejects_blank_name():
    with pytest.raises(PydanticValidationError):
        TargetSpec(name="   ")


def test_target_rejects_blank_url():
    with pytest.raises(PydanticValidationError):
        TargetSpec(name="t", kind="http", base_url="  ")


def test_target_rejects_null_bytes_in_url():
    with pytest.raises(PydanticValidationError):
        TargetSpec(name="t", kind="http", base_url="http://x\x00/")


def test_output_dir_rejects_traversal(tmp_path):
    with pytest.raises(ValidationError) as exc:
        resolve_output_dir("../etc", base=tmp_path)
    assert exc.value.field == "output_dir"
