from types import SimpleNamespace

import pytest

from miraie_ac_mcp.manager import ACDeviceManager


def test_get_device_by_name_is_case_insensitive() -> None:
    manager = ACDeviceManager()
    manager._initialized = True
    manager.devices = [
        SimpleNamespace(friendly_name="Living Room AC"),
        SimpleNamespace(friendly_name="Bedroom AC"),
    ]

    found = manager.get_device_by_name("bedroom ac")
    assert found is manager.devices[1]


def test_get_device_by_name_returns_none_when_missing() -> None:
    manager = ACDeviceManager()
    manager._initialized = True
    manager.devices = [SimpleNamespace(friendly_name="Living Room AC")]

    assert manager.get_device_by_name("Kitchen AC") is None


def test_manager_raises_when_not_initialized() -> None:
    manager = ACDeviceManager()
    with pytest.raises(RuntimeError):
        manager.get_all_devices()
