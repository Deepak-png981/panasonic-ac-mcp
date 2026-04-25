from miraie_ac_mcp.device import Device
from miraie_ac_mcp.device_status import DeviceStatus
from miraie_ac_mcp.enums import (
    DisplayState,
    FanMode,
    HVACMode,
    PowerMode,
    PresetMode,
    SwingMode,
)


class DummyBroker:
    def register_callback(self, topic, callback):
        self.topic = topic
        self.callback = callback

    def set_temperature(self, *_args, **_kwargs):
        pass

    def set_power(self, *_args, **_kwargs):
        pass

    def set_hvac_mode(self, *_args, **_kwargs):
        pass

    def set_fan_mode(self, *_args, **_kwargs):
        pass

    def set_preset_mode(self, *_args, **_kwargs):
        pass

    def set_vertical_swing_mode(self, *_args, **_kwargs):
        pass

    def set_horizontal_swing_mode(self, *_args, **_kwargs):
        pass


def _baseline_status() -> DeviceStatus:
    return DeviceStatus(
        is_online=True,
        temperature=24.0,
        room_temp=28.0,
        power_mode=PowerMode.ON,
        fan_mode=FanMode.AUTO,
        display_state=DisplayState.ON,
        hvac_mode=HVACMode.COOL,
        preset_mode=PresetMode.NONE,
        horizontal_swing_mode=SwingMode.AUTO,
        vertical_swing_mode=SwingMode.AUTO,
    )


def _device() -> Device:
    return Device(
        device_id="dev-1",
        name="living-room-ac",
        friendly_name="Living Room AC",
        control_topic="home/ac/control",
        status_topic="home/ac/status",
        connection_status_topic="home/ac/connectionStatus",
        model_name="CS-X",
        mac_address="aa:bb:cc",
        category="ac",
        brand="Panasonic",
        firmware_version="1.0",
        serial_number="123",
        model_number="CS-123",
        product_serial_number="PSN-1",
        status=_baseline_status(),
        broker=DummyBroker(),
        area_name="Living Room",
    )


def test_parse_status_response_maps_payload_to_enums() -> None:
    device = _device()
    payload = {
        "onlineStatus": "true",
        "actmp": "23",
        "rmtmp": "27",
        "ps": "on",
        "acfs": "medium",
        "acdc": "off",
        "acmd": "dry",
        "acpm": "off",
        "acem": "on",
        "acvs": 2,
        "achs": 5,
    }

    status = device._parse_status_response(payload)

    assert status.is_online is True
    assert status.temperature == 23.0
    assert status.room_temp == 27.0
    assert status.power_mode is PowerMode.ON
    assert status.fan_mode is FanMode.MEDIUM
    assert status.display_state is DisplayState.OFF
    assert status.hvac_mode is HVACMode.DRY
    assert status.preset_mode is PresetMode.ECO
    assert status.vertical_swing_mode is SwingMode.TWO
    assert status.horizontal_swing_mode is SwingMode.FIVE


def test_parse_status_response_preserves_previous_online_state() -> None:
    device = _device()
    device.status.is_online = False
    payload = {
        "actmp": "25",
        "rmtmp": "29",
        "ps": "off",
        "acfs": "low",
        "acdc": "on",
        "acmd": "fan",
        "acpm": "off",
        "acem": "off",
        "acvs": 0,
        "achs": 0,
    }

    status = device._parse_status_response(payload)
    assert status.is_online is False
