"""A MirAIe device and the operations that can be performed on it."""

from __future__ import annotations

from typing import Callable

from .broker import MirAIeBroker
from .device_status import DeviceStatus
from .enums import DisplayState, FanMode, HVACMode, PowerMode, PresetMode, SwingMode
from .utils import to_float


class Device:
    """A MirAIe AC device with control and status callbacks."""

    _broker: MirAIeBroker
    _callbacks: list[Callable[[], None]]

    def __init__(
        self,
        device_id: str,
        name: str,
        friendly_name: str,
        control_topic: str,
        status_topic: str,
        connection_status_topic: str,
        model_name: str,
        mac_address: str,
        category: str,
        brand: str,
        firmware_version: str,
        serial_number: str,
        model_number: str,
        product_serial_number: str,
        status: DeviceStatus,
        broker: MirAIeBroker,
        area_name: str,
    ):
        self.device_id = device_id
        self.name = name
        self.friendly_name = friendly_name
        self.control_topic = control_topic
        self.status_topic = status_topic
        self.connection_status_topic = connection_status_topic
        self.model_name = model_name
        self.mac_address = mac_address
        self.category = category
        self.brand = brand
        self.firmware_version = firmware_version
        self.serial_number = serial_number
        self.model_number = model_number
        self.product_serial_number = product_serial_number
        self.status = status
        self.area_name = area_name

        self._broker = broker
        self._callbacks = []
        self._broker.register_callback(self.status_topic, self.status_callback_handler)
        self._broker.register_callback(
            self.connection_status_topic, self.connection_callback_handler
        )

    def _publish_state(self) -> None:
        for callback in self._callbacks:
            callback()

    def status_callback_handler(self, status: dict) -> None:
        """Handle MQTT messages on the device status topic."""
        self.status = self._parse_status_response(status)
        self._publish_state()

    def _parse_status_response(self, payload: dict) -> DeviceStatus:
        is_online = self.status.is_online
        if "onlineStatus" in payload:
            is_online = payload["onlineStatus"] == "true"

        return DeviceStatus(
            is_online=is_online,
            temperature=to_float(payload["actmp"]),
            room_temp=to_float(payload["rmtmp"]),
            power_mode=PowerMode(payload["ps"]),
            fan_mode=FanMode(payload["acfs"]),
            display_state=DisplayState(payload["acdc"]),
            hvac_mode=HVACMode(payload["acmd"]),
            preset_mode=_parse_preset_mode(payload),
            vertical_swing_mode=SwingMode(payload["acvs"]),
            horizontal_swing_mode=SwingMode(payload["achs"]),
        )

    def connection_callback_handler(self, status: dict) -> None:
        """Handle MQTT messages on the connection status topic."""
        if "onlineStatus" in status:
            self.status.is_online = status["onlineStatus"] == "true"
            self._publish_state()

    def set_temperature(self, temp: float) -> None:
        """Set the target temperature."""
        self._broker.set_temperature(self.control_topic, temp)

    def turn_on(self) -> None:
        """Turn the device on."""
        self._broker.set_power(self.control_topic, PowerMode.ON)

    def turn_off(self) -> None:
        """Turn the device off."""
        self._broker.set_power(self.control_topic, PowerMode.OFF)

    def set_hvac_mode(self, mode: HVACMode) -> None:
        """Set the HVAC mode."""
        self._broker.set_hvac_mode(self.control_topic, mode)

    def set_fan_mode(self, mode: FanMode) -> None:
        """Set the fan speed."""
        self._broker.set_fan_mode(self.control_topic, mode)

    def set_preset_mode(self, mode: PresetMode) -> None:
        """Set the preset mode (e.g. eco, boost)."""
        self._broker.set_preset_mode(self.control_topic, mode)

    def set_vertical_swing_mode(self, mode: SwingMode) -> None:
        """Set the vertical swing position."""
        self._broker.set_vertical_swing_mode(self.control_topic, mode)

    def set_horizontal_swing_mode(self, mode: SwingMode) -> None:
        """Set the horizontal swing position."""
        self._broker.set_horizontal_swing_mode(self.control_topic, mode)

    def register_callback(self, callback: Callable[[], None]) -> None:
        """Register a state-change callback."""
        self._callbacks.append(callback)

    def remove_callback(self, callback: Callable[[], None]) -> None:
        """Remove a previously-registered state-change callback."""
        self._callbacks.remove(callback)


def _parse_preset_mode(payload: dict) -> PresetMode:
    if payload.get("acpm") == "on":
        return PresetMode.BOOST
    if payload.get("acem") == "on":
        return PresetMode.ECO
    return PresetMode.NONE
