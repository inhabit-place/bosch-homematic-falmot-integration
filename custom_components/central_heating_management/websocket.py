"""WebSocket commands used by the panel."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import config_validation as cv

from .const import DOMAIN, MODES
from .controller import HeatingController, RoomError
from .discovery import (
    async_find_areas,
    async_find_channels,
    async_find_temperature_sensors,
    async_find_thermostats,
)


def _range(low: float, high: float) -> vol.All:
    return vol.All(vol.Coerce(float), vol.Range(min=low, max=high))


PERCENT = _range(0, 100)

ROOM_SCHEMA = vol.Schema(
    {
        vol.Optional("id"): str,
        vol.Required("area_id"): vol.All(str, vol.Length(min=1)),
        vol.Required("thermostat"): cv.entity_domain("climate"),
        vol.Optional("temperature_sensor", default=None): vol.Maybe(
            cv.entity_domain("sensor")
        ),
        vol.Required("channels"): [cv.entity_domain(["number", "sensor"])],
        vol.Optional("min_level", default=0): PERCENT,
        vol.Optional("max_level", default=100): PERCENT,
    }
)

SETTINGS_SCHEMA = vol.Schema(
    {
        vol.Optional("proportional_band"): _range(0.5, 20),
        vol.Optional("base_level"): PERCENT,
        vol.Optional("reset_time"): _range(0, 1440),
        vol.Optional("min_change"): _range(1, 50),
        vol.Optional("write_interval"): _range(1, 240),
        vol.Optional("sensor_timeout"): _range(1, 1440),
        vol.Optional("emergency_level"): PERCENT,
        vol.Optional("frost_temperature"): _range(3, 15),
    }
)


@callback
def async_register(hass: HomeAssistant) -> None:
    """Register all commands."""
    for command in (
        ws_subscribe,
        ws_options,
        ws_save_room,
        ws_delete_room,
        ws_set_mode,
        ws_save_settings,
    ):
        websocket_api.async_register_command(hass, command)


@callback
def _controller(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> HeatingController | None:
    if controller := hass.data.get(DOMAIN):
        return controller
    connection.send_error(msg["id"], "not_loaded", "Central Heating Management is not loaded.")
    return None


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/subscribe"})
@callback
def ws_subscribe(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Send the state of all rooms now and after every change."""
    if (controller := _controller(hass, connection, msg)) is None:
        return

    @callback
    def send() -> None:
        connection.send_message(
            websocket_api.event_message(msg["id"], controller.async_snapshot())
        )

    connection.subscriptions[msg["id"]] = controller.async_add_listener(send)
    connection.send_result(msg["id"])
    send()


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/options"})
@websocket_api.require_admin
@callback
def ws_options(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Return the areas, thermostats, sensors and channels that can be mapped."""
    connection.send_result(
        msg["id"],
        {
            "areas": async_find_areas(hass),
            "thermostats": async_find_thermostats(hass),
            "temperature_sensors": async_find_temperature_sensors(hass),
            "channels": async_find_channels(hass),
        },
    )


@websocket_api.websocket_command(
    {vol.Required("type"): f"{DOMAIN}/room/save", vol.Required("room"): ROOM_SCHEMA}
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_save_room(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Create or update a room."""
    if (controller := _controller(hass, connection, msg)) is None:
        return
    try:
        room_id = await controller.async_save_room(msg["room"])
    except RoomError as err:
        connection.send_error(msg["id"], "invalid_room", str(err))
        return
    connection.send_result(msg["id"], {"id": room_id})


@websocket_api.websocket_command(
    {vol.Required("type"): f"{DOMAIN}/room/delete", vol.Required("room_id"): str}
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_delete_room(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Delete a room."""
    if (controller := _controller(hass, connection, msg)) is None:
        return
    await controller.async_delete_room(msg["room_id"])
    connection.send_result(msg["id"])


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/room/set_mode",
        vol.Required("room_id"): str,
        vol.Required("mode"): vol.In(MODES),
        vol.Optional("manual_level"): PERCENT,
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_set_mode(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Change the mode of a room."""
    if (controller := _controller(hass, connection, msg)) is None:
        return
    try:
        await controller.async_set_mode(
            msg["room_id"], msg["mode"], msg.get("manual_level")
        )
    except RoomError as err:
        connection.send_error(msg["id"], "invalid_room", str(err))
        return
    connection.send_result(msg["id"])


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/settings/save",
        vol.Required("settings"): SETTINGS_SCHEMA,
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_save_settings(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Change the global settings."""
    if (controller := _controller(hass, connection, msg)) is None:
        return
    await controller.async_save_settings(msg["settings"])
    connection.send_result(msg["id"])
