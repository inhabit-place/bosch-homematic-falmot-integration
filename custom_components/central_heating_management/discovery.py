"""Find thermostats and FALMOT channels in Home Assistant."""

from __future__ import annotations

import re
from typing import Any

from homeassistant.core import HomeAssistant, State, callback
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er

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
def async_find_areas(hass: HomeAssistant) -> list[dict[str, Any]]:
    """Return all areas by name."""
    areas = ar.async_get(hass).async_list_areas()
    return sorted(
        ({"area_id": area.id, "name": area.name} for area in areas),
        key=lambda item: item["name"].lower(),
    )


def plain_name(name: str) -> str:
    """Return a name for comparing: "Guest Room Thermostat" matches "guest room"."""
    words = name.casefold().split()
    if len(words) > 1 and words[-1] in ("thermostat", "twinguard"):
        words.pop()
    return " ".join(words)


class AreaFinder:
    """Find the area of an entity.

    A new device often has no area yet, but is named after its room.
    """

    def __init__(self, hass: HomeAssistant) -> None:
        """Read the areas once."""
        self._devices = dr.async_get(hass)
        self._by_name = {
            plain_name(area["name"]): area["area_id"] for area in async_find_areas(hass)
        }

    def find(self, entry: er.RegistryEntry | None, state: State) -> str | None:
        """Return the area id."""
        device = (
            self._devices.async_get(entry.device_id)
            if entry and entry.device_id
            else None
        )
        if area_id := (entry and entry.area_id) or (device and device.area_id):
            return area_id
        if device and (name := device.name_by_user or device.name):
            if area_id := self._by_name.get(plain_name(name)):
                return area_id
        return self._by_name.get(plain_name(state.name))


@callback
def async_find_thermostats(hass: HomeAssistant) -> list[dict[str, Any]]:
    """Return all thermostats, Bosch SHC first."""
    registry = er.async_get(hass)
    finder = AreaFinder(hass)
    result = []
    for state in hass.states.async_all("climate"):
        entry = registry.async_get(state.entity_id)
        result.append(
            {
                "entity_id": state.entity_id,
                "name": state.name,
                "area_id": finder.find(entry, state),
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


@callback
def async_find_regulations(hass: HomeAssistant) -> list[dict[str, Any]]:
    """Return everything that can regulate heating or hot water."""
    return [
        {"entity_id": state.entity_id, "name": state.name}
        for domain in ("climate", "water_heater")
        for state in sorted(hass.states.async_all(domain), key=lambda s: s.name.lower())
    ]


@callback
def async_find_setpoints(hass: HomeAssistant) -> list[dict[str, Any]]:
    """Return numbers that hold a temperature."""
    return [
        {"entity_id": state.entity_id, "name": state.name}
        for state in sorted(
            hass.states.async_all("number"), key=lambda s: s.name.lower()
        )
        if state.attributes.get("unit_of_measurement") in ("°C", "°F")
    ]
