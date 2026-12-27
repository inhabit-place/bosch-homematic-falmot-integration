"""Tests against a real Home Assistant core."""

import pytest
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
)

from custom_components.central_heating_management import controller as controller_module
from custom_components.central_heating_management.const import DOMAIN
from custom_components.central_heating_management.discovery import async_find_thermostats
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import (
    area_registry as ar,
    device_registry as dr,
    entity_registry as er,
)

CLIMATE = "climate.living"
CH1, CH2 = "number.falmot_ch1", "number.falmot_ch2"


class Clock:
    now = 10_000.0

    def monotonic(self):
        return self.now


@pytest.fixture
def clock(monkeypatch):
    clock = Clock()
    monkeypatch.setattr(controller_module, "time", clock)
    return clock


def climate(hass, current=20.0, target=21.0, mode="auto"):
    hass.states.async_set(
        CLIMATE, mode, {"current_temperature": current, "temperature": target}
    )


def channel(hass, entity_id, level, **attributes):
    hass.states.async_set(entity_id, str(level), {"min": 0, "max": 101, **attributes})


@pytest.fixture
async def ctl(hass, clock, hass_storage):
    """Loaded integration with one room and P-only regulation (1 K = 20 %)."""
    climate(hass)
    channel(hass, CH1, 0)
    channel(hass, CH2, 0)
    entry = MockConfigEntry(domain=DOMAIN)
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    ctl = hass.data[DOMAIN]
    for name in ("Living", "Bath", "Kitchen"):
        ar.async_get(hass).async_create(name)
    await ctl.async_save_settings({"proportional_band": 5, "base_level": 0, "reset_time": 0})
    ctl.room_id = await ctl.async_save_room(room())
    ctl.entry = entry
    yield ctl
    if entry.state.name == "LOADED":
        await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()


def room(**changes):
    return {
        "area_id": "living",
        "thermostat": CLIMATE,
        "temperature_sensor": None,
        "channels": [CH1, CH2],
        "min_level": 0,
        "max_level": 100,
        **changes,
    }


@pytest.fixture
def writes(hass, ctl):
    """Record writes and let the channels follow."""
    calls = []

    async def set_value(call):
        calls.append((call.data["entity_id"], call.data["value"]))
        channel(hass, call.data["entity_id"], call.data["value"])

    hass.services.async_register("number", "set_value", set_value)
    return calls


async def test_level_follows_thermostat(hass, ctl, writes, clock):
    await ctl.async_run()
    assert writes == [(CH1, 20.0), (CH2, 20.0)]

    writes.clear()  # a new set temperature is sent at once
    climate(hass, target=22.0)
    await ctl.async_run()
    assert writes == [(CH1, 40.0), (CH2, 40.0)]

    writes.clear()  # a drifting temperature waits for the write interval
    climate(hass, current=20.5, target=22.0)
    clock.now += 60
    await ctl.async_run()
    assert writes == []
    clock.now += 600
    await ctl.async_run()
    assert writes == [(CH1, 30.0), (CH2, 30.0)]

    writes.clear()  # and has to be large enough
    climate(hass, current=20.6, target=22.0)
    clock.now += 700
    await ctl.async_run()
    assert writes == [(CH1, 30.5), (CH2, 30.5)]  # only a refresh


async def test_cold_room_opens_at_once_with_slow_correction(hass, ctl, writes):
    await ctl.async_save_settings(
        {"proportional_band": 1, "base_level": 20, "reset_time": 720}
    )
    await ctl.async_run()  # 1 K too cold, valves closed
    assert writes == [(CH1, 100.0), (CH2, 100.0)]


class Falmot:
    """Closes a valve 770 s after the last level, like firmware 1.6.2."""

    def __init__(self, hass, clock, lose_every=0):
        self.hass, self.clock, self.lose_every = hass, clock, lose_every
        self.level, self.received, self.calls, self.closed = 0.0, 0.0, 0, 0
        hass.services.async_register("number", "set_value", self.set_value)

    async def set_value(self, call):
        value = call.data["value"]
        if call.data["entity_id"] != CH1 or value == self.level:
            return  # the Homematic integration skips unchanged values
        self.calls += 1
        if self.lose_every and self.calls % self.lose_every == 0:
            return
        self.level, self.received = value, self.clock.now
        channel(self.hass, CH1, value)

    def tick(self):
        self.clock.now += 60
        if self.level and self.clock.now - self.received >= 770:
            self.level = 0.0
            self.closed += 1
            channel(self.hass, CH1, 0)


@pytest.mark.parametrize("lose_every", [0, 2, 3])
@pytest.mark.parametrize(("target", "level"), [(21.0, 20), (22.5, 50), (30, 100)])
async def test_valve_stays_open_despite_device_timeout(
    hass, ctl, clock, lose_every, target, level
):
    falmot = Falmot(hass, clock, lose_every)
    await ctl.async_save_room(room(id=ctl.room_id, channels=[CH1]))
    climate(hass, target=target)
    for _ in range(15):
        await ctl.async_run()
        falmot.tick()
    for _ in range(300):
        await ctl.async_run()
        falmot.tick()
        assert abs(falmot.level - level) <= 0.5
    assert falmot.closed == 0
    assert ctl.async_snapshot()["rooms"][0]["channels"][0]["status"] == "ok"


async def test_closed_valve_is_not_refreshed(hass, ctl, clock):
    falmot = Falmot(hass, clock)
    climate(hass, current=25)
    for _ in range(60):
        await ctl.async_run()
        falmot.tick()
    assert falmot.calls == 0


async def test_slow_drift_is_not_lost(hass, ctl, writes, clock):
    await ctl.async_run()
    writes.clear()
    for step in range(1, 11):
        climate(hass, current=round(20 - step * 0.05, 2))
        clock.now += 700
        await ctl.async_run()
    # Refreshes repeat 20 until the change is large enough.
    sent = [value for entity, value in writes if entity == CH1]
    first = next(value for value in sent if value not in (20.0, 20.5))
    assert first == 25.0


@pytest.mark.parametrize(
    ("current", "mode", "level", "status"),
    [
        (20.0, "off", 0.0, "off"),
        (5.0, "off", 100.0, "frost"),
        (20.0, "cool", 0.0, "cooling"),
        (20.0, "heat", 20.0, "ok"),
        (25.0, "auto", 0.0, "ok"),
    ],
)
async def test_modes(hass, ctl, writes, current, mode, level, status):
    climate(hass, current=current, mode=mode)
    await ctl.async_run()
    shown = ctl.async_snapshot()["rooms"][0]
    assert (shown["target_level"], shown["status"]) == (level, status)
    assert shown["level"] == level


async def test_limits(hass, ctl, writes):
    await ctl.async_save_room(room(id=ctl.room_id, min_level=30, max_level=50))
    await ctl.async_run()
    assert writes[-1][1] == 30
    climate(hass, target=30)
    await ctl.async_run()
    assert writes[-1][1] == 50


async def test_lost_level_is_repeated_then_flagged(hass, ctl, writes, clock):
    """The device drops the level shortly after each write."""
    await ctl.async_save_room(room(id=ctl.room_id, channels=[CH1]))
    for _ in range(600):  # ten hours
        await ctl.async_run()
        clock.now += 60
        channel(hass, CH1, 0)
    shown = ctl.async_snapshot()["rooms"][0]["channels"][0]
    assert shown["status"] == "not_holding"
    # Quick attempts first, then one every ten minutes.
    assert 55 <= len(writes) <= 70

    # It recovers by itself once the device keeps the level.
    clock.now += 3600
    await ctl.async_run()
    clock.now += 400
    await ctl.async_run()
    assert ctl.async_snapshot()["rooms"][0]["channels"][0]["status"] == "ok"


async def test_missing_thermostat(hass, ctl, writes, clock):
    await ctl.async_run()
    writes.clear()
    hass.states.async_set(CLIMATE, "unavailable")
    await ctl.async_run()
    clock.now += 29 * 60
    await ctl.async_run()
    assert writes == [(CH1, 20.5), (CH2, 20.5)]  # keeps the last level alive
    writes.clear()
    assert ctl.async_snapshot()["rooms"][0]["status"] == "sensor_missing"
    clock.now += 120
    await ctl.async_run()
    assert writes == [(CH1, 15.0), (CH2, 15.0)]
    assert ctl.async_snapshot()["rooms"][0]["status"] == "emergency"
    climate(hass)
    clock.now += 700
    await ctl.async_run()
    assert writes[-1] == (CH2, 20.0)


async def test_manual_and_monitor(hass, ctl, writes, clock):
    await ctl.async_set_mode(ctl.room_id, "monitor", None)
    await ctl.async_run()
    assert writes == []
    await ctl.async_set_mode(ctl.room_id, "manual", 63)
    await ctl.async_run()
    assert writes == [(CH1, 63.0), (CH2, 63.0)]
    climate(hass, target=28)
    clock.now += 4000
    await ctl.async_run()
    assert writes[2:] == [(CH1, 63.5), (CH2, 63.5)]  # only a refresh


async def test_unavailable_readonly_and_restored_channels(hass, ctl, writes):
    channel(hass, CH1, 40, value_state="restored")
    hass.states.async_set(CH2, "unavailable")
    hass.states.async_set("sensor.old", "12")
    await ctl.async_save_room(
        room(id=ctl.room_id, channels=[CH1, CH2, "sensor.old"])
    )
    await ctl.async_run()
    assert writes == []
    shown = ctl.async_snapshot()["rooms"][0]
    assert [c["status"] for c in shown["channels"]] == [
        "unavailable",
        "unavailable",
        "read_only",
    ]
    assert shown["level"] == 12


async def test_fraction_scale(hass, ctl, writes):
    hass.states.async_set(CH1, "0.0", {"max": 1.01})
    await ctl.async_run()
    assert writes[0] == (CH1, 0.2)


async def test_write_error_is_shown(hass, ctl, clock):
    async def fail(call):
        raise HomeAssistantError("CCU offline")

    hass.services.async_register("number", "set_value", fail)
    await ctl.async_run()
    shown = ctl.async_snapshot()["rooms"][0]["channels"][0]
    assert (shown["status"], shown["error"]) == ("error", "CCU offline")


async def test_separate_sensor_in_fahrenheit(hass, ctl, writes):
    hass.states.async_set("sensor.t", "66.2", {"unit_of_measurement": "°F"})  # 19 °C
    await ctl.async_save_room(room(id=ctl.room_id, temperature_sensor="sensor.t"))
    await ctl.async_run()
    assert writes[0] == (CH1, 40.0)


async def test_debounced_event_triggers_write(hass, ctl, writes, freezer):
    from datetime import timedelta

    from pytest_homeassistant_custom_component.common import async_fire_time_changed

    await ctl.async_run()
    writes.clear()
    climate(hass, target=23)
    await hass.async_block_till_done()
    freezer.tick(timedelta(seconds=3))
    async_fire_time_changed(hass)
    await hass.async_block_till_done(wait_background_tasks=True)
    assert writes == [(CH1, 60.0), (CH2, 60.0)]


async def test_reload_and_remove(hass, ctl, writes, hass_storage):
    await ctl.async_set_mode(ctl.room_id, "manual", 40)
    assert await hass.config_entries.async_reload(ctl.entry.entry_id)
    new = hass.data[DOMAIN]
    assert new is not ctl
    assert new.rooms[ctl.room_id]["manual_level"] == 40
    assert ctl.async_snapshot()["running"] is False
    await hass.config_entries.async_remove(ctl.entry.entry_id)
    assert DOMAIN not in hass_storage


def add_falmot(hass):
    homematic = MockConfigEntry(domain="homematicip_local")
    homematic.add_to_hass(hass)
    device = dr.async_get(hass).async_get_or_create(
        config_entry_id=homematic.entry_id,
        identifiers={("homematicip_local", "0001")},
        model="HmIP-FALMOT-C12",
        name="FALMOT",
    )
    registry = er.async_get(hass)

    def add(domain, unique_id, **kw):
        return registry.async_get_or_create(
            domain, "homematicip_local", unique_id,
            config_entry=homematic, device_id=device.id, **kw,
        )  # fmt: skip

    add("sensor", "homematicip_local_0001_1_level")
    add("number", "homematicip_local_0001_1_level", suggested_object_id="ch1")
    add("sensor", "homematicip_local_0001_10_level_status")
    add("sensor", "homematicip_local_0001_2_level", suggested_object_id="ch2")
    add("number", "homematicip_local_loom_0001_10_level", suggested_object_id="ch10",
        disabled_by=er.RegistryEntryDisabler.INTEGRATION)  # fmt: skip


async def test_websocket(hass, ctl, writes, hass_ws_client):
    add_falmot(hass)
    client = await hass_ws_client(hass)

    async def send(kind, **data):
        await client.send_json_auto_id({"type": f"{DOMAIN}/{kind}", **data})
        while (msg := await client.receive_json())["type"] == "event":
            pass
        return msg

    options = (await send("options"))["result"]
    assert [(c["channel"], c["entity_id"], c["writable"], c["enabled"]) for c in options["channels"]] == [
        (1, "number.ch1", True, True),
        (2, "sensor.ch2", False, True),
        (10, "number.ch10", True, False),
    ]  # fmt: skip
    assert [a["name"] for a in options["areas"]] == ["Bath", "Kitchen", "Living"]
    assert options["thermostats"][0]["entity_id"] == CLIMATE

    new = {"area_id": "bath", "thermostat": CLIMATE, "channels": [CH1]}
    assert "already belongs to Living" in (await send("room/save", room=new))["error"]["message"]
    new["channels"] = ["number.ch1"]
    assert not (await send("room/save", room={**new, "min_level": 60, "max_level": 50}))["success"]
    assert not (await send("room/save", room={**new, "area_id": "nowhere"}))["success"]
    assert "already has a room" in (await send("room/save", room={**new, "area_id": "living"}))["error"]["message"]
    room_id = (await send("room/save", room=new))["result"]["id"]
    assert ctl.rooms[room_id]["name"] == "Bath"

    er.async_get(hass).async_update_entity("number.ch1", new_entity_id="number.bath")
    await hass.async_block_till_done()
    assert ctl.rooms[room_id]["channels"] == ["number.bath"]

    assert (await send("room/set_mode", room_id=room_id, mode="manual", manual_level=20))["success"]
    assert not (await send("room/set_mode", room_id="x", mode="auto"))["success"]
    assert not (await send("settings/save", settings={"proportional_band": 0}))["success"]
    assert (await send("settings/save", settings={"proportional_band": 4}))["success"]
    assert (await send("room/delete", room_id=room_id))["success"]
    assert list(ctl.rooms) == [ctl.room_id]


@pytest.mark.parametrize("name", ["Living", "living Thermostat"])
async def test_thermostat_without_area_is_matched_by_name(hass, ctl, name):
    hass.states.async_set("climate.new", "heat", {"friendly_name": name})
    hass.states.async_set("climate.other", "heat", {"friendly_name": "Living 2"})
    areas = {t["entity_id"]: t["area_id"] for t in async_find_thermostats(hass)}
    assert (areas["climate.new"], areas["climate.other"]) == ("living", None)


async def test_room_follows_its_area(hass, ctl):
    def shown():
        return ctl.async_snapshot()["rooms"][0]["config"]["name"]

    areas = ar.async_get(hass)
    areas.async_update("living", name="Lounge")
    await hass.async_block_till_done()
    assert shown() == "Lounge"
    areas.async_delete("living")
    await hass.async_block_till_done()
    assert shown() == "Lounge"  # and it goes on regulating


async def test_room_from_older_version(hass, ctl):
    del ctl.rooms[ctl.room_id]["area_id"]
    assert ctl.async_snapshot()["rooms"][0]["config"]["name"] == "Living"
    await ctl.async_save_room(room(id=ctl.room_id, area_id="kitchen"))
    assert ctl.async_snapshot()["rooms"][0]["config"]["name"] == "Kitchen"


async def test_homematic_rooms_start_as_display_only(hass, ctl, writes):
    entry = er.async_get(hass).async_get_or_create("climate", "homematicip_local", "x")
    data = room(area_id="kitchen", thermostat=entry.entity_id, channels=["number.k"])
    room_id = await ctl.async_save_room(data)
    assert ctl.rooms[room_id]["mode"] == "monitor"
    assert ctl.rooms[ctl.room_id]["mode"] == "auto"
    channel(hass, "number.k", 40)
    hass.states.async_set(entry.entity_id, "heat", {"current_temperature": 20, "temperature": 24})
    await ctl.async_run()
    assert "number.k" not in [entity for entity, _ in writes]


async def test_normal_users_can_only_look(hass, ctl, hass_ws_client, hass_read_only_access_token):
    client = await hass_ws_client(hass, hass_read_only_access_token)
    await client.send_json_auto_id({"type": f"{DOMAIN}/subscribe"})
    assert (await client.receive_json())["success"]
    assert (await client.receive_json())["event"]["rooms"][0]["config"]["name"] == "Living"
    await client.send_json_auto_id(
        {"type": f"{DOMAIN}/room/set_mode", "room_id": ctl.room_id, "mode": "manual"}
    )
    assert (await client.receive_json())["error"]["code"] == "unauthorized"


@pytest.mark.parametrize(("base_level", "band"), [(25, 2), (None, 1.0)])
async def test_import_from_old_domain(hass, hass_storage, base_level, band):
    settings = {"proportional_band": 2}
    if base_level is not None:
        settings["base_level"] = base_level
    old_room = {**room(channels=[CH1]), "id": "r1", "name": "Living", "mode": "auto", "manual_level": 0}
    hass_storage["floor_heating_rooms"] = {
        "version": 1,
        "key": "floor_heating_rooms",
        "data": {"rooms": [old_room], "settings": settings, "integrals": {}},
    }
    old = MockConfigEntry(domain="floor_heating_rooms")
    old.add_to_hass(hass)
    entry = MockConfigEntry(domain=DOMAIN)
    entry.add_to_hass(hass)

    # Imported, but never regulates next to the old version.
    assert not await hass.config_entries.async_setup(entry.entry_id)
    assert entry.state.name == "SETUP_RETRY"
    assert DOMAIN not in hass.data

    # Deleting the old version also deletes its file.
    await hass.config_entries.async_remove(old.entry_id)
    del hass_storage["floor_heating_rooms"]
    assert await hass.config_entries.async_reload(entry.entry_id)
    ctl = hass.data[DOMAIN]
    assert list(ctl.rooms) == ["r1"]
    assert ctl.settings["proportional_band"] == band
    await hass.config_entries.async_unload(entry.entry_id)


async def test_config_flow(hass):
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    assert result["type"] == "form"
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    assert result["type"] == "create_entry"
    await hass.async_block_till_done()
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    assert result["reason"] == "single_instance_allowed"
    entry = hass.config_entries.async_entries(DOMAIN)[0]
    await hass.config_entries.async_unload(entry.entry_id)
