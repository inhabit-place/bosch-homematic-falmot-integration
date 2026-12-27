"""Tests for the heating curve."""

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.central_heating_management import heat_source as module
from custom_components.central_heating_management.const import DOMAIN
from custom_components.central_heating_management.heat_source import (
    DEFAULT_CURVE,
    curve_step,
)
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er

from .test_integration import ctl  # noqa: F401
from .test_integration import clock as _clock

clock = _clock
PUMP, OUTDOOR = "climate.pump", "sensor.outdoor"


def pump(hass, temperature=30, mode="heat"):
    hass.states.async_set(PUMP, mode, {"temperature": temperature})


@pytest.fixture
async def hp(hass, ctl, clock, monkeypatch):  # noqa: F811
    """Heat pump with the default curve switched on, 7 degrees outside."""
    monkeypatch.setattr(module, "time", clock)
    ctl.calls = []

    async def set_temperature(call):
        ctl.calls.append((call.data["temperature"], call.data["hvac_mode"]))
        pump(hass, call.data["temperature"], call.data["hvac_mode"])

    hass.services.async_register("climate", "set_temperature", set_temperature)
    pump(hass)
    hass.states.async_set(OUTDOOR, "7")
    circuit = {"regulation": PUMP, "actual": None, "target": None}
    source_id = await ctl.async_save_source(
        {"name": "Pump", "heating": circuit, "outdoor_sensor": OUTDOOR, "curve_enabled": True}
    )
    ctl.heat_pump = ctl.sources[source_id]
    ctl.save = lambda **data: ctl.async_save_source({"id": source_id, **data})
    await hass.async_block_till_done()
    return ctl


async def outdoor(hass, value):
    hass.states.async_set(OUTDOOR, str(value))
    await hass.async_block_till_done()


@pytest.mark.parametrize(
    ("value", "temperature"),
    [(-20, 45), (-15, 40), (-10, 38), (-5, 36), (-1, 36), (0, 35), (5, 32), (10, 29), (15, 27)],
)
def test_steps(value, temperature):
    assert DEFAULT_CURVE[curve_step(DEFAULT_CURVE, value)]["temperature"] == temperature


async def test_follows_outdoor_temperature(hass, hp):
    assert hp.calls == [(32, "heat")]
    await outdoor(hass, 6)  # same step, nothing to send
    assert len(hp.calls) == 1
    await outdoor(hass, -3)
    await outdoor(hass, 20)
    assert hp.calls[1:] == [(36, "heat"), (27, "auto")]


async def test_manual_change_lasts_until_the_outdoor_temperature_changes(hass, hp):
    pump(hass, 40)
    await hass.async_block_till_done()
    await hp.heat_pump.async_run()
    assert len(hp.calls) == 1
    await outdoor(hass, 8)
    assert hp.calls[1:] == [(32, "heat")]


async def test_does_not_switch_on(hass, hp):
    pump(hass, 32, "off")
    await outdoor(hass, -20)
    assert len(hp.calls) == 1
    assert hp.heat_pump.status == "off"
    pump(hass, 32, "heat")
    await hass.async_block_till_done()
    assert hp.calls[1:] == [(45, "heat")]


async def test_sensor_failure_keeps_temperature(hass, hp):
    await outdoor(hass, "unavailable")
    assert hp.heat_pump.status == "no_outdoor"
    await outdoor(hass, "nan")
    await outdoor(hass, 3276.7)  # what a boiler without outdoor sensor reports
    assert hp.heat_pump.status == "no_outdoor"
    await outdoor(hass, 7)
    assert len(hp.calls) == 1


async def test_failed_write_is_repeated_later(hass, hp, clock):  # noqa: F811
    tries = []

    async def fail(call):
        tries.append(1)
        raise HomeAssistantError("cloud down")

    hass.services.async_register("climate", "set_temperature", fail)
    await outdoor(hass, -20)
    await hp.heat_pump.async_run()
    assert len(tries) == 1
    assert (hp.heat_pump.status, hp.heat_pump.error) == ("error", "cloud down")
    clock.now += 301
    await hp.heat_pump.async_run()
    assert len(tries) == 2


async def test_disabled_and_reload(hass, hp):
    await hp.save(curve_enabled=False)
    await outdoor(hass, -20)
    assert len(hp.calls) == 1
    assert await hass.config_entries.async_reload(hp.entry.entry_id)
    (source,) = hass.data[DOMAIN].sources.values()
    assert source.config["heating"]["regulation"] == PUMP


async def test_renamed_outdoor_sensor(hass, hp):
    entry = er.async_get(hass).async_get_or_create("sensor", "x", "1", suggested_object_id="o")
    await hp.save(outdoor_sensor=entry.entity_id)
    er.async_get(hass).async_update_entity(entry.entity_id, new_entity_id="sensor.new")
    await hass.async_block_till_done()
    assert hp.heat_pump.config["outdoor_sensor"] == "sensor.new"


async def test_websocket(hass, hp, hass_ws_client):
    client = await hass_ws_client(hass)

    async def save(**config):
        await client.send_json_auto_id({"type": f"{DOMAIN}/source/save", "source": {"id": hp.heat_pump.config["id"], **config}})
        return await client.receive_json()

    step = {"temperature": 30, "hvac_mode": "heat"}
    assert (await save(curve=[{"below": 5, **step}, {"below": None, **step}]))["success"]
    for limits in ([], [5], [None, None], [5, 5, None], [6, 5, None]):
        assert not (await save(curve=[{"below": x, **step} for x in limits]))["success"]
    assert not (await save(outdoor_sensor=None))["success"]  # the curve needs it
    assert (await save(outdoor_sensor=None, curve_enabled=False))["success"]


async def test_several_sources(hass, hp):
    circuit = {"regulation": PUMP, "actual": None, "target": None}
    with pytest.raises(HomeAssistantError, match="already belongs to Pump"):
        await hp.async_save_source({"name": "Copy", "heating": circuit})
    await hp.save(areas=["living", "bath"])
    sensors = {"regulation": None, "actual": "sensor.flow", "target": "sensor.flow_set"}
    boiler = await hp.async_save_source(
        {"name": "Boiler", "kind": "gas_boiler", "heating": sensors, "areas": ["bath"]}
    )
    assert hp.heat_pump.config["areas"] == ["living"]  # one source per area
    with pytest.raises(HomeAssistantError, match="can be set"):
        await hp.async_save_source(
            {"id": boiler, "outdoor_sensor": OUTDOOR, "curve_enabled": True}
        )
    names = [s["config"]["name"] for s in hp.async_snapshot()["sources"]]
    assert names == ["Boiler", "Pump"]
    await hp.async_delete_source(boiler)
    await outdoor(hass, -20)
    assert hp.calls[-1] == (45, "heat")
    assert len(hp.sources) == 1


async def test_curve_sets_a_number(hass, hp):
    values = []

    async def set_value(call):
        values.append(call.data["value"])
        hass.states.async_set("number.flow", str(float(call.data["value"])))

    hass.services.async_register("number", "set_value", set_value)
    hass.states.async_set("number.flow", "50.0")
    await hp.save(heating={"regulation": None, "actual": None, "target": "number.flow"})
    assert values == [32]
    await outdoor(hass, 8)
    await outdoor(hass, 2)
    assert values == [32, 35]


async def test_heat_pump_of_version_0_5_is_kept(hass, hass_storage):
    old = {
        "heating": {"regulation": PUMP, "actual": None, "target": None},
        "hot_water": {"regulation": None, "actual": None, "target": None},
        "outdoor_sensor": OUTDOOR,
        "curve_enabled": False,
        "curve": DEFAULT_CURVE,
    }
    data = {"rooms": [], "settings": {}, "heat_pump": old}
    hass_storage[DOMAIN] = {"version": 1, "key": DOMAIN, "data": data}
    entry = MockConfigEntry(domain=DOMAIN)
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    (source,) = hass.data[DOMAIN].sources.values()
    assert source.config["heating"]["regulation"] == PUMP
    assert source.config["areas"] == []
    await hass.config_entries.async_unload(entry.entry_id)
