"""A MirAIe home aggregating its registered devices."""

from __future__ import annotations

from .device import Device


class Home:
    """A MirAIe home and its registered devices, keyed by device id."""

    home_id: str
    devices: dict[str, Device]

    def __init__(self, home_id: str, devices: list[Device]):
        self.home_id = home_id
        self.devices = {d.device_id: d for d in devices}

    def get_device(self, device_id: str) -> Device | None:
        """Return the device with ``device_id`` or ``None`` if not registered."""
        return self.devices.get(device_id)
