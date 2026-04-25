from contextlib import asynccontextmanager
from types import SimpleNamespace

import pytest

from miraie_ac_mcp import server


class FakeDevice:
    def __init__(self, friendly_name: str):
        self.friendly_name = friendly_name
        self.device_id = f"id-{friendly_name.lower().replace(' ', '-')}"
        self.model_name = "CS-X"
        self.last_temp = None
        self.turned_on = False

    def turn_on(self) -> None:
        self.turned_on = True

    def turn_off(self) -> None:
        self.turned_on = False

    def set_temperature(self, value: int) -> None:
        self.last_temp = value

    def set_fan_mode(self, _value) -> None:
        pass

    def set_hvac_mode(self, _value) -> None:
        pass

    def set_preset_mode(self, _value) -> None:
        pass

    def set_vertical_swing_mode(self, _value) -> None:
        pass

    def set_horizontal_swing_mode(self, _value) -> None:
        pass


@pytest.fixture
def fake_manager(monkeypatch):
    living = FakeDevice("Living Room AC")
    bedroom = FakeDevice("Bedroom AC")
    devices = [living, bedroom]

    manager = SimpleNamespace(
        get_all_devices=lambda: devices,
        get_device_by_name=lambda name: next(
            (d for d in devices if d.friendly_name.lower() == name.lower()), None
        ),
    )

    @asynccontextmanager
    async def fake_context():
        yield manager

    monkeypatch.setattr(server, "get_device_context", fake_context)
    return devices


async def test_get_device_status_returns_all_devices(fake_manager) -> None:
    result = await server.call_tool("get_device_status", {})
    assert "Living Room AC" in result[0].text
    assert "Bedroom AC" in result[0].text


async def test_turn_on_single_device(fake_manager) -> None:
    result = await server.call_tool("turn_on_device", {"device_name": "Bedroom AC"})
    assert "Turned on Bedroom AC" in result[0].text


async def test_set_temperature_all_devices(fake_manager) -> None:
    result = await server.call_tool("set_temperature", {"temperature": 22})
    assert "Set temperature to 22°C for 2 devices" in result[0].text
    assert all(device.last_temp == 22 for device in fake_manager)


async def test_unknown_tool_returns_error() -> None:
    result = await server.call_tool("unknown_tool", {})
    assert "Unknown tool" in result[0].text
