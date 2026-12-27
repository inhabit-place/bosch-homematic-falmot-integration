"""Tests for the heating curve."""

import pytest

from custom_components.central_heating_management import heat_pump as module
from custom_components.central_heating_management.const import DOMAIN
from custom_components.central_heating_management.heat_pump import (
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
    await ctl.async_save_heat_pump(
        {"heating": circuit, "outdoor_sensor": OUTDOOR, "curve_enabled": True}
    )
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
    await hp.async_save_heat_pump({"curve_enabled": False})
    await outdoor(hass, -20)
    assert len(hp.calls) == 1
    assert await hass.config_entries.async_reload(hp.entry.entry_id)
    assert hass.data[DOMAIN].heat_pump.config["heating"]["regulation"] == PUMP


async def test_renamed_outdoor_sensor(hass, hp):
    entry = er.async_get(hass).async_get_or_create("sensor", "x", "1", suggested_object_id="o")
    await hp.async_save_heat_pump({"outdoor_sensor": entry.entity_id})
    er.async_get(hass).async_update_entity(entry.entity_id, new_entity_id="sensor.new")
    await hass.async_block_till_done()
    assert hp.heat_pump.config["outdoor_sensor"] == "sensor.new"


async def test_websocket(hass, hp, hass_ws_client):
    client = await hass_ws_client(hass)

    async def save(**config):
        await client.send_json_auto_id({"type": f"{DOMAIN}/heat_pump/save", "config": config})
        return await client.receive_json()

    step = {"temperature": 30, "hvac_mode": "heat"}
    assert (await save(curve=[{"below": 5, **step}, {"below": None, **step}]))["success"]
    for limits in ([], [5], [None, None], [5, 5, None], [6, 5, None]):
        assert not (await save(curve=[{"below": x, **step} for x in limits]))["success"]
    assert not (await save(outdoor_sensor=None))["success"]  # the curve needs it
    assert (await save(outdoor_sensor=None, curve_enabled=False))["success"]
