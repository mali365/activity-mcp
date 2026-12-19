import pytest
from pydantic import TypeAdapter, ValidationError

from activity_mcp.schemas import Minutes

adapter = TypeAdapter(Minutes)


@pytest.mark.parametrize("value", [1, 60, 1440])
def test_minutes_accepts_valid_values(value):
    assert adapter.validate_python(value) == value


@pytest.mark.parametrize("value", [0, -5, 1441, "abc", None])
def test_minutes_rejects_invalid_values(value):
    with pytest.raises(ValidationError):
        adapter.validate_python(value)