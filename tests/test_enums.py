from miraie_ac_mcp.enums import FanMode, HVACMode, SwingMode
from miraie_ac_mcp.server import list_tools


def test_hvac_mode_does_not_expose_heat() -> None:
    assert "heat" not in [mode.value for mode in HVACMode]


def test_fan_mode_contains_quiet() -> None:
    assert FanMode.QUIET.value == "quiet"


def test_swing_mode_zero_maps_to_auto() -> None:
    assert SwingMode(0) is SwingMode.AUTO


async def test_tool_schema_matches_supported_hvac_modes() -> None:
    tools = await list_tools()
    mode_tool = next(tool for tool in tools if tool.name == "set_mode")
    mode_values = mode_tool.inputSchema["properties"]["mode"]["enum"]
    assert "heat" not in mode_values
