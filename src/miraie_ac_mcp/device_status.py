"""The status snapshot of a single MirAIe device."""

from dataclasses import dataclass

from .enums import DisplayState, FanMode, HVACMode, PowerMode, PresetMode, SwingMode


@dataclass
class DeviceStatus:
    """A point-in-time status snapshot of a MirAIe AC device."""

    is_online: bool
    temperature: float
    room_temp: float
    power_mode: PowerMode
    fan_mode: FanMode
    display_state: DisplayState
    hvac_mode: HVACMode
    preset_mode: PresetMode
    horizontal_swing_mode: SwingMode
    vertical_swing_mode: SwingMode
