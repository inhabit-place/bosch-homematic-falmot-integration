"""Find out what to show for every floor and area."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Collection
from typing import Any

from homeassistant.core import HomeAssistant, State, callback
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import floor_registry as fr

from .const import PLATFORM_BOSCH, PLATFORM_HOMEMATIC
from .discovery import AreaFinder, plain_name

HIDDEN = "none"
# A climate entity that can be set higher than this controls water, not a room.
MAX_ROOM_TEMPERATURE = 40


def _device_class(state: State) -> str | None:
    return state.attributes.get("device_class")


@callback
def async_build_floors(
    hass: HomeAssistant,
    rooms: Collection[dict[str, Any]],
    overrides: dict[str, str],
    excluded: Collection[str | None],
) -> list[dict[str, Any]]:
    """Return all floors with their areas and the entities that describe them.

    An area without any usable temperature has "temperature": None.
    """
    finder = AreaFinder(hass)
    devices = dr.async_get(hass)
    by_area: dict[str, list[tuple[er.RegistryEntry, State]]] = defaultdict(list)
    for entry in er.async_get(hass).entities.values():
        if (
            entry.domain not in ("climate", "sensor", "binary_sensor")
            or entry.disabled_by
            or entry.hidden_by
            or entry.entity_category
            or entry.entity_id in excluded
            or (state := hass.states.get(entry.entity_id)) is None
            or (area_id := finder.find(entry, state)) is None
        ):
            continue
        by_area[area_id].append((entry, state))

    room_by_area = {room.get("area_id"): room for room in rooms}

    def describe(area: ar.AreaEntry) -> dict[str, Any]:
        entries = by_area[area.id]
        room = room_by_area.get(area.id)
        climate = room["thermostat"] if room else None
        if climate is None:
            thermostats = [
                (
                    entry.platform not in (PLATFORM_BOSCH, PLATFORM_HOMEMATIC),
                    entry.entity_id,
                )
                for entry, state in entries
                if entry.domain == "climate"
                and "current_temperature" in state.attributes
                and (state.attributes.get("max_temp") or 0) <= MAX_ROOM_TEMPERATURE
            ]
            climate = min(thermostats)[1] if thermostats else None

        humidity = [
            (entry.device_id, entry.entity_id)
            for entry, state in entries
            if entry.domain == "sensor" and _device_class(state) == "humidity"
        ]
        humid_devices = {device for device, _ in humidity if device}

        def rank(entry: er.RegistryEntry, state: State) -> int | None:
            """Tell room temperatures from those of disks, inverters or pipes."""
            if plain_name(state.name) == plain_name(f"{area.name} temperature"):
                return 0
            if entry.device_id in humid_devices:
                return 1
            if entry.platform in (PLATFORM_BOSCH, PLATFORM_HOMEMATIC):
                device = devices.async_get(entry.device_id) if entry.device_id else None
                if device and "FALMOT" not in (device.model or "").upper():
                    return 2
            return None

        ranked = sorted(
            (value, entry.entity_id)
            for entry, state in entries
            if entry.domain == "sensor"
            and _device_class(state) == "temperature"
            and (value := rank(entry, state)) is not None
        )
        automatic = (
            area.temperature_entity_id
            or (room["temperature_sensor"] if room else None)
            or (ranked[0][1] if ranked and (ranked[0][0] < 2 or not climate) else None)
            or climate
        )
        override = overrides.get(area.id)
        temperature = automatic if override is None else override
        if temperature == HIDDEN:
            temperature = None

        entry = er.async_get(hass).async_get(temperature) if temperature else None
        device_id = entry.device_id if entry else None
        humidity.sort(key=lambda item: (item[0] != device_id, item[1]))
        return {
            "area_id": area.id,
            "name": area.name,
            "automatic": automatic,
            "override": override,
            "temperature": temperature,
            "climate": climate,
            "humidity": area.humidity_entity_id
            or (humidity[0][1] if humidity else None),
            "air": [
                entry.entity_id
                for entry, state in entries
                if entry.domain == "sensor"
                and (
                    state.attributes.get("unit_of_measurement") == "ppm"
                    or _device_class(state) == "carbon_dioxide"
                )
            ],
            "smoke": [
                entry.entity_id
                for entry, state in entries
                if entry.domain == "binary_sensor" and _device_class(state) == "smoke"
            ],
            "room_id": room["id"] if room else None,
        }

    areas = list(ar.async_get(hass).async_list_areas())
    result = [
        {
            "floor_id": floor.floor_id,
            "name": floor.name,
            "areas": [
                describe(area) for area in areas if area.floor_id == floor.floor_id
            ],
        }
        for floor in fr.async_get(hass).async_list_floors()
    ]
    # Areas without a floor are only shown if somebody set them up on purpose.
    loose = [
        describe(area)
        for area in areas
        if area.floor_id is None and (area.id in room_by_area or area.id in overrides)
    ]
    if loose:
        result.append({"floor_id": None, "name": "No floor", "areas": loose})
    return result
