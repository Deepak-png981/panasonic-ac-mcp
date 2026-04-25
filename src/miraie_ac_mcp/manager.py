"""Device manager used by the MCP server and tests."""

from __future__ import annotations

import os
from typing import Optional

from dotenv import load_dotenv

from .api import MirAIeAPI
from .device import Device
from .enums import AuthType

load_dotenv()


class ACDeviceManager:
    """Manage MirAIe API lifecycle and expose convenient device accessors."""

    def __init__(self, auth_type: AuthType = AuthType.MOBILE):
        self.login_id = os.getenv("MIRAIE_LOGIN_ID")
        self.password = os.getenv("MIRAIE_PASSWORD")
        self.auth_type = auth_type
        self.api: Optional[MirAIeAPI] = None
        self.devices: list[Device] = []
        self._initialized = False

    async def __aenter__(self) -> "ACDeviceManager":
        self.api = MirAIeAPI(
            auth_type=self.auth_type,
            login_id=self.login_id or "",
            password=self.password or "",
        )
        await self.api.__aenter__()
        await self.api.initialize()
        self.devices = list(self.api.devices)
        self._initialized = True
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        if self.api:
            await self.api.__aexit__(exc_type, exc_val, exc_tb)
        self._initialized = False

    def get_device_by_name(self, name: str) -> Optional[Device]:
        if not self._initialized:
            raise RuntimeError(
                "ACDeviceManager not initialized. Use within async context."
            )

        target = name.lower()
        for device in self.devices:
            if device.friendly_name.lower() == target:
                return device
        return None

    def get_all_devices(self) -> list[Device]:
        if not self._initialized:
            raise RuntimeError(
                "ACDeviceManager not initialized. Use within async context."
            )
        return list(self.devices)
