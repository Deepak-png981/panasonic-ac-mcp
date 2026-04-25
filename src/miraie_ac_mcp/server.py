"""MCP stdio server exposing MirAIe AC controls."""

from __future__ import annotations

import asyncio
import json
import sys
from contextlib import asynccontextmanager
from typing import Any

try:
    from mcp.server import Server
    from mcp.server.stdio import stdio_server
    from mcp.types import TextContent, Tool
except ImportError:  # pragma: no cover - test fallback when mcp is unavailable
    from dataclasses import dataclass

    @dataclass
    class Tool:
        name: str
        description: str
        inputSchema: dict[str, Any]

    @dataclass
    class TextContent:
        type: str
        text: str

    class Server:  # type: ignore[override]
        def __init__(self, _name: str):
            pass

        def list_tools(self):
            def decorator(func):
                return func

            return decorator

        def call_tool(self):
            def decorator(func):
                return func

            return decorator

        async def run(self, *_args, **_kwargs):
            return None

        def create_initialization_options(self):
            return {}

    @asynccontextmanager
    async def stdio_server():
        yield (None, None)


from .enums import FanMode, HVACMode, PresetMode, SwingMode
from .manager import ACDeviceManager

device_manager: ACDeviceManager | None = None
server = Server("miraie-ac-mcp")


@asynccontextmanager
async def get_device_context():
    """Yield an initialized device manager for the duration of one tool call."""
    global device_manager
    if device_manager is None:
        device_manager = ACDeviceManager()
    async with device_manager as manager:
        yield manager


def _text(value: str | dict[str, Any]) -> list[TextContent]:
    if isinstance(value, dict):
        return [TextContent(type="text", text=json.dumps(value, indent=2))]
    return [TextContent(type="text", text=value)]


@server.list_tools()
async def list_tools() -> list[Tool]:
    """List all AC control tools exposed by this server."""
    return [
        Tool(
            name="get_device_status",
            description="Get status of all AC devices including their names and IDs.",
            inputSchema={"type": "object", "properties": {}, "required": []},
        ),
        Tool(
            name="turn_on_device",
            description=(
                "Turn on one device by name, or all devices if name is omitted."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "device_name": {
                        "type": "string",
                        "description": "Device friendly name (optional).",
                    }
                },
                "required": [],
            },
        ),
        Tool(
            name="turn_off_device",
            description=(
                "Turn off one device by name, or all devices if name is omitted."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "device_name": {
                        "type": "string",
                        "description": "Device friendly name (optional).",
                    }
                },
                "required": [],
            },
        ),
        Tool(
            name="set_temperature",
            description="Set temperature (16-30C) for one device or all devices.",
            inputSchema={
                "type": "object",
                "properties": {
                    "temperature": {
                        "type": "integer",
                        "minimum": 16,
                        "maximum": 30,
                        "description": "Temperature in Celsius.",
                    },
                    "device_name": {
                        "type": "string",
                        "description": "Device friendly name (optional).",
                    },
                },
                "required": ["temperature"],
            },
        ),
        Tool(
            name="set_fan_mode",
            description="Set fan mode for one device or all devices.",
            inputSchema={
                "type": "object",
                "properties": {
                    "fan_mode": {
                        "type": "string",
                        "enum": ["auto", "quiet", "low", "medium", "high"],
                    },
                    "device_name": {"type": "string"},
                },
                "required": ["fan_mode"],
            },
        ),
        Tool(
            name="set_mode",
            description="Set HVAC mode for one device or all devices.",
            inputSchema={
                "type": "object",
                "properties": {
                    "mode": {
                        "type": "string",
                        "enum": ["auto", "cool", "dry", "fan"],
                    },
                    "device_name": {"type": "string"},
                },
                "required": ["mode"],
            },
        ),
        Tool(
            name="set_preset_mode",
            description="Set preset mode for one device or all devices.",
            inputSchema={
                "type": "object",
                "properties": {
                    "preset_mode": {"type": "string", "enum": ["none", "eco", "boost"]},
                    "device_name": {"type": "string"},
                },
                "required": ["preset_mode"],
            },
        ),
        Tool(
            name="set_vertical_swing_mode",
            description="Set vertical swing mode for one device or all devices.",
            inputSchema={
                "type": "object",
                "properties": {
                    "vertical_swing_mode": {
                        "type": "string",
                        "enum": ["0", "1", "2", "3", "4", "5"],
                    },
                    "device_name": {"type": "string"},
                },
                "required": ["vertical_swing_mode"],
            },
        ),
        Tool(
            name="set_horizontal_swing_mode",
            description="Set horizontal swing mode for one device or all devices.",
            inputSchema={
                "type": "object",
                "properties": {
                    "horizontal_swing_mode": {
                        "type": "string",
                        "enum": ["0", "1", "2", "3", "4", "5"],
                    },
                    "device_name": {"type": "string"},
                },
                "required": ["horizontal_swing_mode"],
            },
        ),
        Tool(
            name="get_device_details",
            description="Get details and callable methods for one device by name.",
            inputSchema={
                "type": "object",
                "properties": {"device_name": {"type": "string"}},
                "required": ["device_name"],
            },
        ),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
    """Route an MCP tool call to device operations."""
    try:
        if name == "get_device_status":
            return await _get_device_status()
        if name == "turn_on_device":
            return await _power_operation(arguments.get("device_name"), turn_on=True)
        if name == "turn_off_device":
            return await _power_operation(arguments.get("device_name"), turn_on=False)
        if name == "set_temperature":
            return await _set_temperature(
                arguments["temperature"], arguments.get("device_name")
            )
        if name == "set_fan_mode":
            return await _set_fan_mode(
                arguments["fan_mode"], arguments.get("device_name")
            )
        if name == "set_mode":
            return await _set_mode(arguments["mode"], arguments.get("device_name"))
        if name == "set_preset_mode":
            return await _set_preset_mode(
                arguments["preset_mode"], arguments.get("device_name")
            )
        if name == "set_vertical_swing_mode":
            return await _set_vertical_swing_mode(
                arguments["vertical_swing_mode"], arguments.get("device_name")
            )
        if name == "set_horizontal_swing_mode":
            return await _set_horizontal_swing_mode(
                arguments["horizontal_swing_mode"], arguments.get("device_name")
            )
        if name == "get_device_details":
            return await _get_device_details(arguments["device_name"])
        return _text(f"Error: Unknown tool '{name}'")
    except Exception as exc:
        error_msg = f"Error executing {name}: {exc}"
        print(error_msg, file=sys.stderr)
        return _text(error_msg)


async def _get_device_status() -> list[TextContent]:
    async with get_device_context() as manager:
        devices = manager.get_all_devices()
        payload = {
            "device_count": len(devices),
            "devices": [
                {
                    "name": device.friendly_name,
                    "device_id": getattr(device, "device_id", "unknown"),
                    "model": getattr(device, "model_name", "unknown"),
                }
                for device in devices
            ],
        }
        return _text(payload)


async def _power_operation(device_name: str | None, turn_on: bool) -> list[TextContent]:
    action = "on" if turn_on else "off"
    async with get_device_context() as manager:
        if device_name:
            device = manager.get_device_by_name(device_name)
            if not device:
                return _text(f"Error: Device '{device_name}' not found")
            if turn_on:
                device.turn_on()
            else:
                device.turn_off()
            return _text(f"Turned {action} {device.friendly_name}")

        devices = manager.get_all_devices()
        for device in devices:
            if turn_on:
                device.turn_on()
            else:
                device.turn_off()
        return _text(f"Turned {action} {len(devices)} devices")


async def _set_temperature(
    temperature: int, device_name: str | None
) -> list[TextContent]:
    async with get_device_context() as manager:
        if device_name:
            device = manager.get_device_by_name(device_name)
            if not device:
                return _text(f"Error: Device '{device_name}' not found")
            device.set_temperature(temperature)
            return _text(f"Set {device.friendly_name} to {temperature}°C")

        devices = manager.get_all_devices()
        for device in devices:
            device.set_temperature(temperature)
        return _text(f"Set temperature to {temperature}°C for {len(devices)} devices")


async def _set_fan_mode(fan_mode: str, device_name: str | None) -> list[TextContent]:
    mode_enum = FanMode(fan_mode)
    return await _apply_mode_to_devices(
        device_name=device_name,
        apply_one=lambda d: d.set_fan_mode(mode_enum),
        message_one=lambda d: f"Set {d.friendly_name} fan mode to {mode_enum.value}",
        message_many=lambda d: f"Set {d.friendly_name} fan mode to {mode_enum.value}",
    )


async def _set_mode(mode: str, device_name: str | None) -> list[TextContent]:
    mode_enum = HVACMode(mode)
    return await _apply_mode_to_devices(
        device_name=device_name,
        apply_one=lambda d: d.set_hvac_mode(mode_enum),
        message_one=lambda d: f"Set {d.friendly_name} mode to {mode_enum.value}",
        message_many=lambda d: f"Set {d.friendly_name} mode to {mode_enum.value}",
    )


async def _set_preset_mode(
    preset_mode: str, device_name: str | None
) -> list[TextContent]:
    mode_enum = PresetMode(preset_mode)
    return await _apply_mode_to_devices(
        device_name=device_name,
        apply_one=lambda d: d.set_preset_mode(mode_enum),
        message_one=lambda d: f"Set {d.friendly_name} preset mode to {mode_enum.value}",
        message_many=lambda d: (
            f"Set {d.friendly_name} preset mode to {mode_enum.value}"
        ),
    )


async def _set_vertical_swing_mode(
    vertical_swing_mode: str, device_name: str | None
) -> list[TextContent]:
    mode_enum = SwingMode(int(vertical_swing_mode))
    return await _apply_mode_to_devices(
        device_name=device_name,
        apply_one=lambda d: d.set_vertical_swing_mode(mode_enum),
        message_one=lambda d: (
            f"Set {d.friendly_name} vertical swing mode to {mode_enum.value}"
        ),
        message_many=lambda d: (
            f"Set {d.friendly_name} vertical swing mode to {mode_enum.value}"
        ),
    )


async def _set_horizontal_swing_mode(
    horizontal_swing_mode: str, device_name: str | None
) -> list[TextContent]:
    mode_enum = SwingMode(int(horizontal_swing_mode))
    return await _apply_mode_to_devices(
        device_name=device_name,
        apply_one=lambda d: d.set_horizontal_swing_mode(mode_enum),
        message_one=lambda d: (
            f"Set {d.friendly_name} horizontal swing mode to {mode_enum.value}"
        ),
        message_many=lambda d: (
            f"Set {d.friendly_name} horizontal swing mode to {mode_enum.value}"
        ),
    )


async def _apply_mode_to_devices(
    device_name: str | None,
    apply_one,
    message_one,
    message_many,
) -> list[TextContent]:
    async with get_device_context() as manager:
        if device_name:
            device = manager.get_device_by_name(device_name)
            if not device:
                return _text(f"Error: Device '{device_name}' not found")
            apply_one(device)
            return _text(message_one(device))

        devices = manager.get_all_devices()
        messages: list[str] = []
        for device in devices:
            apply_one(device)
            messages.append(message_many(device))
        return _text("\n".join(messages))


async def _get_device_details(device_name: str) -> list[TextContent]:
    async with get_device_context() as manager:
        device = manager.get_device_by_name(device_name)
        if not device:
            return _text(f"Error: Device '{device_name}' not found")

        details = {
            "name": device.friendly_name,
            "device_id": getattr(device, "device_id", "unknown"),
            "model": getattr(device, "model_name", "unknown"),
            "available_methods": [
                method
                for method in dir(device)
                if not method.startswith("_") and callable(getattr(device, method))
            ],
        }
        return _text(details)


async def main() -> None:
    """Main stdio entrypoint used by MCP clients."""
    print("Starting MirAIe AC MCP Server...", file=sys.stderr)
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream, write_stream, server.create_initialization_options()
        )


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nShutting down server...", file=sys.stderr)
    except Exception as exc:
        print(f"Server error: {exc}", file=sys.stderr)
        sys.exit(1)
