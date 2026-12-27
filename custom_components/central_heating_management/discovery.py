"""Find thermostats and FALMOT channels in Home Assistant."""

from __future__ import annotations

import re
from typing import Any

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import (
    area_registry as ar,
    device_registry as dr,
    entity_registry as er,
)

from .const import PLATFORM_BOSCH, PLATFORM_HOMEMATIC

# homematicip_local_<address>_<channel>_level
CHANNEL_UNIQUE_ID = re.compile(r"_(\d+)_level(?:_sensor)?$", re.IGNORECASE)


@callback
def _friendly_name(hass: HomeAssistant, entry: er.RegistryEntry) -> str:
    state = hass.states.get(entry.entity_id)
    return (
        (state.name if state else None)
        or entry.name
        or entry.original_name
        or entry.entity_id
    )


@callback
def _area_id(hass: HomeAssistant, entry: er.RegistryEntry) -> str | None:
    if entry.area_id is None and entry.device_id:
        device = dr.async_get(hass).async_get(entry.device_id)
        return device.area_id if device else None
    return entry.area_id


@callback
def async_find_areas(hass: HomeAssistant) -> list[dict[str, Any]]:
    """Return all areas by name."""
    areas = ar.async_get(hass).async_list_areas()
    return sorted(
        ({"area_id": area.id, "name": area.name} for area in areas),
        key=lambda item: item["name"].lower(),
    )


def _plain_name(name: str) -> str:
    """Return a name for comparing: "Guest Room Thermostat" matches "guest room"."""
    words = name.casefold().split()
    if len(words) > 1 and words[-1] == "thermostat":
        words.pop()
    return " ".join(words)


@callback
def async_find_thermostats(hass: HomeAssistant) -> list[dict[str, Any]]:
    """Return all thermostats, Bosch SHC first."""
    registry = er.async_get(hass)
    # A new thermostat often has no area yet, but is named after its room.
    by_name = {
        _plain_name(area["name"]): area["area_id"] for area in async_find_areas(hass)
    }
    result = []
    for state in hass.states.async_all("climate"):
        entry = registry.async_get(state.entity_id)
        result.append(
            {
                "entity_id": state.entity_id,
                "name": state.name,
                "area_id": (_area_id(hass, entry) if entry else None)
                or by_name.get(_plain_name(state.name)),
                "bosch": bool(entry and entry.platform == PLATFORM_BOSCH),
                "has_temperature": "current_temperature" in state.attributes,
            }
        )
    return sorted(result, key=lambda item: (not item["bosch"], item["name"].lower()))


@callback
def async_find_temperature_sensors(hass: HomeAssistant) -> list[dict[str, Any]]:
    """Return all temperature sensors, Bosch SHC first."""
    registry = er.async_get(hass)
    result = []
    for state in hass.states.async_all("sensor"):
        if state.attributes.get("device_class") != "temperature":
            continue
        entry = registry.async_get(state.entity_id)
        result.append(
            {
                "entity_id": state.entity_id,
                "name": state.name,
                "bosch": bool(entry and entry.platform == PLATFORM_BOSCH),
            }
        )
    return sorted(result, key=lambda item: (not item["bosch"], item["name"].lower()))


@callback
def async_find_channels(hass: HomeAssistant) -> list[dict[str, Any]]:
    """Return the level entity of every FALMOT channel.

    Firmware 1.6 and later has a writable level (number entity). Older firmware
    only reports it (sensor entity). After an update both can be registered, so
    the number entity wins.
    """
    devices = dr.async_get(hass)
    found: dict[tuple[str, int], dict[str, Any]] = {}
    for entry in er.async_get(hass).entities.values():
        if (
            entry.platform != PLATFORM_HOMEMATIC
            or entry.domain not in ("number", "sensor")
            or not entry.device_id
            or not (match := CHANNEL_UNIQUE_ID.search(entry.unique_id))
            or not (device := devices.async_get(entry.device_id))
            or "FALMOT" not in (device.model or "").upper()
        ):
            continue
        writable = entry.domain == "number"
        key = (entry.device_id, int(match[1]))
        if key in found and not writable:
            continue
        found[key] = {
            "entity_id": entry.entity_id,
            "name": _friendly_name(hass, entry),
            "device": device.name_by_user or device.name or device.model,
            "channel": key[1],
            "writable": writable,
            "enabled": entry.disabled_by is None,
        }
    return sorted(found.values(), key=lambda item: (item["device"], item["channel"]))
