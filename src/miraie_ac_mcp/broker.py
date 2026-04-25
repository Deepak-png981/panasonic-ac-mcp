"""MQTT broker abstraction used to control MirAIe devices."""

from __future__ import annotations

import json
import math
import random
import ssl
from typing import Callable

from paho.mqtt import client as paho

from .constants import MQTT_HOST, MQTT_PORT
from .enums import FanMode, HVACMode, PowerMode, PresetMode, SwingMode


class MirAIeBroker:
    """Wraps a paho MQTT client for talking to the MirAIe broker."""

    _host: str = MQTT_HOST
    _port: int = MQTT_PORT
    _use_ssl: bool = True
    _username: str
    _password: str
    _topics: list[str]
    _callbacks: dict[str, Callable[[dict], None]]
    _client: paho.Client
    _get_access_token_callback: Callable

    def __init__(self) -> None:
        self._topics = []
        self._callbacks = {}
        self._client = paho.Client(
            client_id=self._generate_client_id(),
            transport="tcp",
            protocol=paho.MQTTv31,
            clean_session=False,
        )

    def init_broker(
        self,
        username: str,
        password: str,
        get_access_token_callback: Callable,
    ) -> None:
        """Initialise the MQTT client with credentials and a token refresh hook."""
        self._username = username
        self._password = password
        self._get_access_token_callback = get_access_token_callback
        self._init_mqtt_client()

    def set_topics(self, topics: list[str]) -> None:
        """Set the topics the client should subscribe to once connected."""
        self._topics = list(topics)

    def register_callback(self, topic: str, callback: Callable[[dict], None]) -> None:
        """Register the callback for messages on ``topic``."""
        self._callbacks[topic] = callback

    def remove_callback(self, topic: str) -> None:
        """Remove the callback for ``topic`` if present."""
        self._callbacks.pop(topic, None)

    def connect(self) -> None:
        """Connect to the MirAIe MQTT broker and start the network loop."""
        self._client.connect(host=self._host, port=self._port)
        self._client.loop_start()

    def reconnect(self, password: str) -> None:
        """Reconnect with a refreshed password (typically a new bearer token)."""
        self._password = password
        self._client.username_pw_set(username=self._username, password=self._password)
        self.connect()

    def disconnect(self) -> None:
        """Stop the network loop and disconnect from the broker."""
        self._client.loop_stop()
        if self._client.is_connected():
            self._client.disconnect()

    def set_temperature(self, topic: str, value: float) -> None:
        """Publish a temperature change for ``topic``."""
        self._client.publish(topic, self._build_temp_message(value))

    def set_power(self, topic: str, value: PowerMode) -> None:
        """Publish a power change for ``topic``."""
        self._client.publish(topic, self._build_power_message(value))

    def set_hvac_mode(self, topic: str, value: HVACMode) -> None:
        """Publish an HVAC-mode change for ``topic``."""
        self._client.publish(topic, self._build_hvac_mode_message(value))

    def set_fan_mode(self, topic: str, value: FanMode) -> None:
        """Publish a fan-mode change for ``topic``."""
        self._client.publish(topic, self._build_fan_mode_message(value))

    def set_preset_mode(self, topic: str, value: PresetMode) -> None:
        """Publish a preset-mode change for ``topic``."""
        self._client.publish(topic, self._build_preset_mode_message(value))

    def set_vertical_swing_mode(self, topic: str, value: SwingMode) -> None:
        """Publish a vertical-swing change for ``topic``."""
        self._client.publish(topic, self._build_vertical_swing_mode_message(value))

    def set_horizontal_swing_mode(self, topic: str, value: SwingMode) -> None:
        """Publish a horizontal-swing change for ``topic``."""
        self._client.publish(topic, self._build_horizontal_swing_mode_message(value))

    def _generate_client_id(self) -> str:
        return f"an{self._generate_random_number(16)}{self._generate_random_number(5)}"

    def _generate_random_number(self, length: int) -> str:
        value = math.floor(random.random() * math.pow(10, length))
        return str(value)

    def _init_mqtt_client(self) -> None:
        self._client.username_pw_set(username=self._username, password=self._password)
        self._client.on_connect = self._on_mqtt_connected
        self._client.on_disconnect = self._on_mqtt_disconnected
        self._client.on_message = self._on_mqtt_message_received

        if self._use_ssl:
            self._client.tls_set(
                certfile=None, keyfile=None, cert_reqs=ssl.CERT_REQUIRED
            )

    def _on_mqtt_connected(self, client: paho.Client, user_data, flags, rc) -> None:
        for topic in self._topics:
            client.subscribe(topic, qos=1)

    def _on_mqtt_disconnected(self, client: paho.Client, user_data, rc) -> None:
        def callback(username: str, password: str) -> None:
            self._client.username_pw_set(username, password)
            self._client.reconnect()

        if rc != 0:
            self._get_access_token_callback(callback)

    def _on_mqtt_message_received(
        self, client: paho.Client, user_data, message
    ) -> None:
        parsed = json.loads(message.payload.decode("utf-8"))
        callback_func = self._callbacks.get(message.topic)
        if callback_func is not None:
            callback_func(parsed)

    def _build_power_message(self, mode: PowerMode) -> str:
        message = self._build_base_message()
        message["ps"] = str(mode.value)
        return json.dumps(message)

    def _build_temp_message(self, temp: float) -> str:
        message = self._build_base_message()
        message["actmp"] = str(temp)
        return json.dumps(message)

    def _build_hvac_mode_message(self, mode: HVACMode) -> str:
        message = self._build_base_message()
        message["acmd"] = str(mode.value)
        return json.dumps(message)

    def _build_fan_mode_message(self, mode: FanMode) -> str:
        message = self._build_base_message()
        message["acfs"] = str(mode.value)
        return json.dumps(message)

    def _build_preset_mode_message(self, mode: PresetMode) -> str:
        message = self._build_base_message()
        if mode == PresetMode.NONE:
            message["acem"] = "off"
            message["acpm"] = "off"
        elif mode == PresetMode.ECO:
            message["acem"] = "on"
            message["acpm"] = "off"
            message["actmp"] = 26.0
        elif mode == PresetMode.BOOST:
            message["acem"] = "off"
            message["acpm"] = "on"
        return json.dumps(message)

    def _build_vertical_swing_mode_message(self, mode: SwingMode) -> str:
        message = self._build_base_message()
        message["acvs"] = mode.value
        return json.dumps(message)

    def _build_horizontal_swing_mode_message(self, mode: SwingMode) -> str:
        message = self._build_base_message()
        message["achs"] = mode.value
        return json.dumps(message)

    def _build_base_message(self) -> dict:
        return {
            "ki": 1,
            "cnt": "an",
            "sid": "1",
        }
