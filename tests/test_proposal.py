"""Tests for the proposals, with the names real devices use."""

from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.central_heating_management.proposal import (
    async_find_source_devices,
    async_propose,
)
from homeassistant.helpers import device_registry as dr, entity_registry as er

T = {"device_class": "temperature", "unit_of_measurement": "°C"}


def device(hass, platform, name, entities, via=None):
    entry = MockConfigEntry(domain=platform)
    entry.add_to_hass(hass)
    extra = {"via_device_id": via} if via else {}
    dev = dr.async_get(hass).async_get_or_create(
        config_entry_id=entry.entry_id, identifiers={(platform, name)}, name=name, **extra
    )
    for entity_id, state, title, attributes in entities:
        domain, object_id = entity_id.split(".")
        er.async_get(hass).async_get_or_create(
            domain, platform, object_id, suggested_object_id=object_id,
            config_entry=entry, device_id=dev.id,
        )  # fmt: skip
        hass.states.async_set(entity_id, state, {"friendly_name": f"{name} {title}", **attributes})
    return dev.id


def thermostat(hass):
    return device(hass, "bosch_shc", "Gym", [("climate.gym", "heat", "", {"max_temp": 30})])


async def test_heat_pump(hass):
    thermostat(hass)
    pump = device(hass, "aquarea", "HouseHeatPump", [
        ("sensor.hp_outdoor_temperature", "3", "Outdoor temperature", T),
        ("sensor.hp_tank_temperature", "44", "Tank temperature", T),
        ("climate.hp_zone_1", "heat", "House", {"max_temp": 60}),
        ("water_heater.hp_tank", "heating", "Tank", {}),
        ("binary_sensor.hp_defrost", "on", "Defrost", {}),
        ("button.hp_request_defrost", "x", "Request defrost", {}),
        ("sensor.hp_water_pressure", "1.3", "Water pressure", {}),
    ])  # fmt: skip
    assert [d["device_id"] for d in async_find_source_devices(hass)] == [pump]
    found = async_propose(hass, pump)
    assert (found["name"], found["kind"]) == ("HouseHeatPump", "heat_pump")
    assert found["heating"] == {"regulation": "climate.hp_zone_1", "actual": None, "target": None}
    assert found["hot_water"]["regulation"] == "water_heater.hp_tank"
    assert found["outdoor_sensor"] == "sensor.hp_outdoor_temperature"
    assert found["details"] == ["binary_sensor.hp_defrost", "sensor.hp_water_pressure"]


async def test_gas_boiler_behind_a_gateway(hass):
    """Three devices, sensors only, no outdoor sensor connected."""
    gateway = device(hass, "k40", "Gateway", [("sensor.k40_brand", "Bosch", "Brand", {})])
    device(hass, "k40", "Heat source", [
        ("sensor.b_warmeerzeuger_outdoor_temperature", "32767.0", "Outdoor temperature", T),
        ("sensor.b_warmeerzeuger_supply_temperature", "53.5", "System supply temperature", T),
        ("sensor.b_warmeerzeuger_target_supply_temperature", "56.0", "System supply temperature (setpoint)", T),
        ("sensor.b_kessel_supply_temperature_boiler", "53.5", "Internal supply temperature", T),
        ("sensor.b_kessel_outlet_temperatur", "39.2", "Outlet Temp", T),
        ("sensor.b_warmeerzeuger_modulation", "32", "Modulation", {}),
        ("sensor.b_warmeerzeuger_system_pressure", "2.2", "System pressure", {}),
        ("binary_sensor.b_warmeerzeuger_flame_status", "on", "Flame status", {}),
        ("binary_sensor.b_kessel_boiler_air_pressure_switch", "off", "Air pressure switch", {}),
    ], via=gateway)  # fmt: skip
    device(hass, "k40", "DHW 1", [
        ("sensor.b_warmwasser_1_dhw_temperature_dhw_1", "39.2", "DHW temperature", T),
        ("sensor.b_warmwasser_1_target_dhw_temperature_dhw_1", "45.0", "Target DHW temperature", T),
    ], via=gateway)  # fmt: skip
    assert async_find_source_devices(hass) == [
        {"device_id": gateway, "name": "Gateway (DHW 1, Heat source)"}
    ]
    found = async_propose(hass, gateway)
    assert (found["name"], found["kind"]) == ("Gas boiler", "gas_boiler")
    assert found["heating"] == {
        "regulation": None,
        "actual": "sensor.b_warmeerzeuger_supply_temperature",
        "target": "sensor.b_warmeerzeuger_target_supply_temperature",
    }
    assert found["hot_water"] == {
        "regulation": None,
        "actual": "sensor.b_warmwasser_1_dhw_temperature_dhw_1",
        "target": "sensor.b_warmwasser_1_target_dhw_temperature_dhw_1",
    }
    assert found["outdoor_sensor"] is None
    assert found["details"] == [
        "sensor.b_warmeerzeuger_modulation",
        "sensor.b_warmeerzeuger_system_pressure",
        "binary_sensor.b_warmeerzeuger_flame_status",
    ]


async def test_thermostats_are_no_heat_sources(hass):
    thermostat(hass)
    assert async_find_source_devices(hass) == []
