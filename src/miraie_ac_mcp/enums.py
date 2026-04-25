"""Enumerations describing MirAIe device modes and states."""

from enum import Enum


class AuthType(Enum):
    """Authentication strategy used when logging into the MirAIe API."""

    MOBILE = "mobile"
    EMAIL = "email"
    USERNAME = "username"


class DisplayState(Enum):
    """Whether the on-unit display is on or off."""

    ON = "on"
    OFF = "off"


class FanMode(Enum):
    """Fan speed setting reported and accepted by the MirAIe API."""

    AUTO = "auto"
    QUIET = "quiet"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class HVACMode(Enum):
    """HVAC operating modes supported by the MirAIe AC firmware."""

    COOL = "cool"
    AUTO = "auto"
    DRY = "dry"
    FAN = "fan"


class PowerMode(Enum):
    """Power state of the device."""

    ON = "on"
    OFF = "off"


class PresetMode(Enum):
    """Energy / comfort preset modes."""

    NONE = "none"
    ECO = "eco"
    BOOST = "boost"


class SwingMode(Enum):
    """Swing position. ``AUTO`` corresponds to the firmware's value ``0``."""

    AUTO = 0
    ONE = 1
    TWO = 2
    THREE = 3
    FOUR = 4
    FIVE = 5
