"""Tests for the automatic floor views."""

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.central_heating_management.const import DOMAIN
from homeassistant.helpers import (
    area_registry as ar,
    device_registry as dr,
    entity_registry as er,
    floor_registry as fr,
)

from .test_integration import clock, ctl, room  # noqa: F401


@pytest.fixture
def home(hass, ctl):  # noqa: F811
    """Two floors, areas come from the ctl fixture: living, bath, kitchen."""
    ground = fr.async_get(hass).async_create("Ground", level=0)
    fr.async_get(hass).async_create("Garden", level=0)
    areas = ar.async_get(hass)
    for name in ("Server Room", "Hall"):
        areas.async_create(name)
    for area_id in ("living", "bath", "kitchen", "server_room", "hall"):
        areas.async_update(area_id, floor_id=ground.floor_id)

    def device(platform, name, area_id, *entities):
        entry = MockConfigEntry(domain=platform)
        entry.add_to_hass(hass)
        dev = dr.async_get(hass).async_get_or_create(
            config_entry_id=entry.entry_id, identifiers={(platform, name)}, name=name
        )
        dr.async_get(hass).async_update_device(dev.id, area_id=area_id)
        ids = []
        for number, (domain, attributes) in enumerate(entities):
            entity = er.async_get(hass).async_get_or_create(
                domain, platform, f"{name}{number}", config_entry=entry, device_id=dev.id
            )
            hass.states.async_set(entity.entity_id, "20", attributes)
            ids.append(entity.entity_id)
        return ids

    return device


TEMP = ("sensor", {"device_class": "temperature"})
HUMID = ("sensor", {"device_class": "humidity"})
THERMOSTAT = ("climate", {"current_temperature": 20, "max_temp": 30})


def by_area(ctl):  # noqa: F811
    return {a["area_id"]: a for f in ctl.async_floors() for a in f["areas"]}


async def test_with_and_without_thermostat(hass, ctl, home):  # noqa: F811
    thermostat, temp, humid = home("bosch_shc", "Bath thermostat", None, THERMOSTAT, TEMP, HUMID)
    home("synology", "NAS", "server_room", TEMP)
    server_temp, _, air, smoke = home(
        "bosch_shc", "Twinguard", "server_room", TEMP, HUMID,
        ("sensor", {"unit_of_measurement": "ppm"}),
        ("binary_sensor", {"device_class": "smoke"}),
    )  # fmt: skip
    pump, _ = home("aquarea", "Pump", "hall", ("climate", {"current_temperature": 44, "max_temp": 60}), TEMP)

    areas = by_area(ctl)
    # Without an area, but named after it.
    assert (areas["bath"]["climate"], areas["bath"]["temperature"]) == (thermostat, temp)
    assert areas["bath"]["humidity"] == humid
    # Disk temperatures are no room temperatures.
    assert (areas["server_room"]["climate"], areas["server_room"]["temperature"]) == (None, server_temp)
    assert (areas["server_room"]["air"], areas["server_room"]["smoke"]) == ([air], [smoke])
    # Neither is the flow temperature of a heat pump.
    assert areas["hall"]["temperature"] is None
    # A configured room works without any registry entry.
    assert areas["living"]["temperature"] == "climate.living"
    assert areas["living"]["room_id"] == ctl.room_id
    assert [f["name"] for f in ctl.async_floors()] == ["Ground", "Garden"]


async def test_choice_wins(hass, ctl, home, hass_ws_client):  # noqa: F811
    home("bosch_shc", "Kitchen thermostat", None, THERMOSTAT)
    client = await hass_ws_client(hass)
    await client.send_json_auto_id(
        {"type": f"{DOMAIN}/views/save", "views": {"living": "none", "kitchen": "sensor.mine"}}
    )
    assert (await client.receive_json())["success"]
    await client.send_json_auto_id({"type": f"{DOMAIN}/floors"})
    floors = (await client.receive_json())["result"]
    areas = {a["area_id"]: a for a in floors[0]["areas"]}
    assert areas["living"]["temperature"] is None
    assert areas["kitchen"]["temperature"] == "sensor.mine"
    assert areas["kitchen"]["automatic"].startswith("climate.")


async def test_area_setting_and_missing_floor(hass, ctl, home):  # noqa: F811
    hass.states.async_set("sensor.hall", "20", {"device_class": "temperature"})
    registry = ar.async_get(hass)
    entry = er.async_get(hass).async_get_or_create("sensor", "x", "h", suggested_object_id="hall")
    hass.states.async_set(entry.entity_id, "20", {"device_class": "temperature"})
    registry.async_update("hall", temperature_entity_id=entry.entity_id)
    assert by_area(ctl)["hall"]["temperature"] == entry.entity_id
    registry.async_update("living", floor_id=None)
    assert ctl.async_floors()[-1]["name"] == "No floor"
