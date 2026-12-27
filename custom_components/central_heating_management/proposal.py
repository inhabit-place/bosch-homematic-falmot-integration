"""Find devices that produce heat and propose how to set them up."""

from __future__ import annotations

import re
from collections import defaultdict
from typing import Any

from homeassistant.core import HomeAssistant, State, callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er

from .floors import MAX_ROOM_TEMPERATURE

TARGET = re.compile(r"target|set ?point|\bset\b|\bsoll", re.IGNORECASE)
HOT_WATER = re.compile(r"\bdhw|hot ?water|\btank\b|warmwasser|cylinder", re.IGNORECASE)
OUTDOOR = re.compile(r"outdoor|outside|au(ß|ss)en", re.IGNORECASE)
FLOW = re.compile(r"\bsupply|\bflow temp|vorlauf", re.IGNORECASE)
BURNER = re.compile(r"flame|burner|gas.?valve", re.IGNORECASE)
HEAT_PUMP = re.compile(r"heat.?pump|defrost|compressor", re.IGNORECASE)
DETAILS = re.compile(
    r"(flame.status|[_ ]modulation|[_ ]pressure|defrost|pump.status|error.code"
    r"|consumption.today)$",
    re.IGNORECASE,
)


def plausible(value: float) -> bool:
    """Reject the numbers devices report for a missing sensor, like 3276.7."""
    return -80 < value < 300


class _Devices:
    """Devices with everything that is connected through them."""

    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass
        self.registry = dr.async_get(hass)
        self.children: dict[str, list[str]] = defaultdict(list)
        # Iterating gives entries, or ids in older versions of Home Assistant.
        for item in list(self.registry.devices):
            device = self.registry.async_get(item) if isinstance(item, str) else item
            if device is None:
                continue
            if device.via_device_id and device.via_device_id != device.id:
                self.children[device.via_device_id].append(device.id)
        self.entities: dict[str, list[tuple[er.RegistryEntry, State]]] = defaultdict(
            list
        )
        for entry in er.async_get(hass).entities.values():
            if entry.device_id and (state := hass.states.get(entry.entity_id)):
                self.entities[entry.device_id].append((entry, state))

    def family(self, device_id: str) -> list[str]:
        """Return the device and all devices connected through it."""
        found = [device_id]
        for current in found:
            found.extend(c for c in self.children.get(current, []) if c not in found)
        return found

    def name(self, device_id: str) -> str:
        device = self.registry.async_get(device_id)
        return (device and (device.name_by_user or device.name)) or device_id


def _is_flow_climate(state: State) -> bool:
    """Tell the water temperature of a heat source from a room thermostat."""
    return (state.attributes.get("max_temp") or 0) > MAX_ROOM_TEMPERATURE


def _text(state: State) -> str:
    return f"{state.name} {state.entity_id.split('.')[1].replace('_', ' ')}"


@callback
def async_find_source_devices(hass: HomeAssistant) -> list[dict[str, Any]]:
    """Return devices that look like a heat pump or boiler.

    A gateway stands for the devices behind it, if there are only a few. A hub with
    many devices, like a thermostat controller, does not.
    """
    devices = _Devices(hass)

    def suits(device_id: str) -> bool:
        return any(
            entry.domain == "water_heater"
            or (entry.domain == "climate" and _is_flow_climate(state))
            or (
                entry.domain == "sensor"
                and state.attributes.get("device_class") == "temperature"
                and (FLOW.search(_text(state)) or HOT_WATER.search(_text(state)))
            )
            for entry, state in devices.entities.get(device_id, [])
        )

    result: dict[str, dict[str, Any]] = {}
    for device_id in list(devices.entities):
        if not suits(device_id):
            continue
        device = devices.registry.async_get(device_id)
        parent = device.via_device_id if device else None
        root = device_id
        if (
            parent
            and devices.registry.async_get(parent)
            and len(devices.family(parent)) <= 8
        ):
            root = parent
        others = [devices.name(d) for d in devices.family(root) if d != root]
        result[root] = {
            "device_id": root,
            "name": devices.name(root)
            + (f" ({', '.join(sorted(others))})" if others else ""),
        }
    return sorted(result.values(), key=lambda item: item["name"].lower())


@callback
def async_propose(hass: HomeAssistant, device_id: str) -> dict[str, Any]:
    """Return a setup for a device and the entities it offers."""
    devices = _Devices(hass)
    family = devices.family(device_id)
    entries = [item for member in family for item in devices.entities.get(member, [])]

    def first(states: list[State]) -> str | None:
        # The temperature of the whole system says more than that of one part.
        states.sort(
            key=lambda s: (
                "system" not in s.name.lower(),
                "internal" in s.name.lower(),
                s.name,
            )
        )
        return states[0].entity_id if states else None

    temperatures = [
        state
        for entry, state in entries
        if entry.domain == "sensor"
        and state.attributes.get("device_class") == "temperature"
    ]

    def pick(
        wanted: re.Pattern[str], target: bool, *unwanted: re.Pattern[str]
    ) -> str | None:
        return first(
            [
                state
                for state in temperatures
                if wanted.search(_text(state))
                and bool(TARGET.search(_text(state))) == target
                and not any(pattern.search(_text(state)) for pattern in unwanted)
            ]
        )

    def valid(entity_id: str | None) -> str | None:
        state = hass.states.get(entity_id) if entity_id else None
        try:
            return entity_id if state and plausible(float(state.state)) else None
        except ValueError:
            return entity_id

    climate = first(
        [s for e, s in entries if e.domain == "climate" and _is_flow_climate(s)]
    )
    heater = first([s for e, s in entries if e.domain == "water_heater"])
    outdoor = [
        state
        for state in temperatures
        if OUTDOOR.search(_text(state)) and valid(state.entity_id)
    ]
    everything = " ".join(
        [devices.name(member) for member in family] + [_text(s) for _, s in entries]
    )
    if BURNER.search(everything):
        kind = "gas_boiler"
    elif HEAT_PUMP.search(everything):
        kind = "heat_pump"
    else:
        kind = "other"
    own_name = devices.name(device_id)
    return {
        "name": {"gas_boiler": "Gas boiler", "heat_pump": "Heat pump"}.get(
            kind, own_name
        )
        if len(family) > 1
        else own_name,
        "kind": kind,
        "heating": {
            "regulation": climate,
            "actual": None if climate else pick(FLOW, False, HOT_WATER, OUTDOOR),
            "target": None if climate else pick(FLOW, True, HOT_WATER, OUTDOOR),
        },
        "hot_water": {
            "regulation": heater,
            "actual": None if heater else pick(HOT_WATER, False, OUTDOOR),
            "target": None if heater else pick(HOT_WATER, True, OUTDOOR),
        },
        "outdoor_sensor": first(outdoor),
        "details": [
            entry.entity_id
            for entry, _ in entries
            if entry.domain in ("sensor", "binary_sensor")
            and DETAILS.search(entry.entity_id)
        ],
        "entities": [
            {"entity_id": entry.entity_id, "name": state.name}
            for entry, state in sorted(entries, key=lambda item: item[1].name.lower())
        ],
    }
