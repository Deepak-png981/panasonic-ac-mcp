"""High-level async client for the MirAIe REST and MQTT APIs."""

from __future__ import annotations

import asyncio
import math
import random
from typing import Callable

import aiohttp

from .broker import MirAIeBroker
from .constants import (
    DEVICE_DETAILS_URL,
    HOMES_URL,
    HTTP_CLIENT_ID,
    LOGIN_URL,
    STATUS_URL,
)
from .device import Device
from .device_status import DeviceStatus
from .enums import (
    AuthType,
    DisplayState,
    FanMode,
    HVACMode,
    PowerMode,
    PresetMode,
    SwingMode,
)
from .exceptions import (
    AuthException,
    ConnectionException,
    MobileNotRegisteredException,
)
from .home import Home
from .user import User
from .utils import to_float


class MirAIeAPI:
    """The MirAIe API client.

    Use as an async context manager so the underlying ``aiohttp`` session and
    MQTT broker are cleaned up automatically.
    """

    _auth_type: str
    _login_id: str
    _password: str
    _http_session: aiohttp.ClientSession
    _user: User
    _home: Home
    _topics: list[str]
    _broker: MirAIeBroker

    @property
    def devices(self) -> list[Device]:
        """Return the list of registered devices once :meth:`initialize` has run."""
        return list(self._home.devices.values())

    def __init__(self, auth_type: AuthType, login_id: str, password: str):
        self._auth_type = str(auth_type.value)
        self._login_id = login_id
        self._password = password
        self._http_session = aiohttp.ClientSession()
        self._broker = MirAIeBroker()
        self._topics = []

    async def __aenter__(self) -> "MirAIeAPI":
        return self

    async def __aexit__(self, *exc_info) -> None:
        await self._http_session.close()
        self._broker.disconnect()

    async def initialize(self) -> None:
        """Authenticate, fetch the home, and connect to the MQTT broker."""
        self._user = await self._login()
        self._home = await self._get_home_details()
        self._broker.set_topics(self._topics)
        self._broker.init_broker(
            self._home.home_id, self._user.access_token, self.reconnect_broker
        )
        self._broker.connect()

    def reconnect_broker(self, reconnect_callback: Callable) -> None:
        """Re-authenticate and reconnect MQTT with refreshed credentials."""
        loop = self._http_session.loop
        fut = asyncio.run_coroutine_threadsafe(self._login(), loop)

        self._user = fut.result()
        reconnect_callback(self._home.home_id, self._user.access_token)

    async def _login(self) -> User:
        data = {
            "clientId": HTTP_CLIENT_ID,
            "password": self._password,
            "scope": self._get_scope(),
        }
        data[self._auth_type] = self._login_id
        response = await self._http_session.post(LOGIN_URL, json=data)

        if response.status == 200:
            payload = await response.json()
            return User(
                access_token=payload["accessToken"],
                refresh_token=payload["refreshToken"],
                user_id=payload["userId"],
                expires_in=payload["expiresIn"],
            )
        if response.status == 401:
            raise AuthException("Authentication failed")
        if response.status == 412:
            raise MobileNotRegisteredException(await response.json())
        raise ConnectionException(await response.json())

    async def _get_home_details(self) -> Home:
        response = await self._http_session.get(
            HOMES_URL, headers=self._build_http_headers()
        )
        body = await response.json()
        return await self._parse_home_details(body[0])

    async def _parse_home_details(self, json_response: dict) -> Home:
        devices: list[Device] = []

        for space in json_response["spaces"]:
            space_name = space["spaceName"]
            for raw_device in space["devices"]:
                device_id = raw_device["deviceId"]
                topic = str(raw_device["topic"][0])
                device_details = await self._get_device_details(device_id)

                category = str(device_details["category"]).lower()
                if category != "ac":
                    continue

                device_status = await self._get_device_status(device_id)

                device = Device(
                    device_id=device_id,
                    name=str(raw_device["deviceName"]).lower().replace(" ", "-"),
                    friendly_name=raw_device["deviceName"],
                    control_topic=f"{topic}/control",
                    status_topic=f"{topic}/status",
                    connection_status_topic=f"{topic}/connectionStatus",
                    model_name=device_details["modelName"],
                    mac_address=device_details["macAddress"],
                    category=device_details["category"],
                    brand=device_details["brand"],
                    firmware_version=device_details["firmwareVersion"],
                    serial_number=device_details["serialNumber"],
                    model_number=device_details["modelNumber"],
                    product_serial_number=device_details["productSerialNumber"],
                    status=device_status,
                    broker=self._broker,
                    area_name=space_name,
                )

                self._topics.append(device.status_topic)
                self._topics.append(device.connection_status_topic)
                devices.append(device)

        return Home(home_id=json_response["homeId"], devices=devices)

    async def _get_device_details(self, device_id: str) -> dict:
        url = f"{DEVICE_DETAILS_URL}/{device_id}"
        response = await self._http_session.get(url, headers=self._build_http_headers())
        payload = await response.json()
        return payload[0]

    async def _get_device_status(self, device_id: str) -> DeviceStatus:
        response = await self._http_session.get(
            STATUS_URL.replace("{deviceId}", device_id),
            headers=self._build_http_headers(),
        )
        payload = await response.json()

        if payload.get("acpm") == "on":
            preset_mode = PresetMode.BOOST
        elif payload.get("acem") == "on":
            preset_mode = PresetMode.ECO
        else:
            preset_mode = PresetMode.NONE

        return DeviceStatus(
            is_online=payload["onlineStatus"] == "true",
            temperature=to_float(payload["actmp"]),
            room_temp=to_float(payload["rmtmp"]),
            power_mode=PowerMode(payload["ps"]),
            fan_mode=FanMode(payload["acfs"]),
            display_state=DisplayState(payload["acdc"]),
            hvac_mode=HVACMode(payload["acmd"]),
            preset_mode=preset_mode,
            vertical_swing_mode=SwingMode(payload["acvs"]),
            horizontal_swing_mode=SwingMode(payload["achs"]),
        )

    def _build_http_headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self._user.access_token}",
            "Content-Type": "application/json",
        }

    def _get_scope(self) -> str:
        rnd = math.floor(random.random() * 1_000_000_000)
        return f"an{rnd}"
