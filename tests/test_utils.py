from miraie_ac_mcp.utils import INVALID_FLOAT, to_float


def test_to_float_parses_string_value() -> None:
    assert to_float("24.5") == 24.5


def test_to_float_handles_numeric_inputs() -> None:
    assert to_float(18) == 18.0
    assert to_float(19.2) == 19.2


def test_to_float_returns_sentinel_for_invalid_values() -> None:
    assert to_float(None) == INVALID_FLOAT
    assert to_float("") == INVALID_FLOAT
    assert to_float("not-a-number") == INVALID_FLOAT
