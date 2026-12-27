"""Regulate the FALMOT channels of all rooms."""

from __future__ import annotations

import asyncio
import logging
import math
import time
import uuid
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any

from homeassistant.const import (
    ATTR_UNIT_OF_MEASUREMENT,
    STATE_UNAVAILABLE,
    STATE_UNKNOWN,
    UnitOfTemperature,
)
from homeassistant.core import Event, HomeAssistant, State, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import floor_registry as fr
from homeassistant.helpers.event import (
    async_call_later,
    async_track_state_change_event,
    async_track_time_interval,
)
from homeassistant.helpers.storage import Store
from homeassistant.util.unit_conversion import TemperatureConverter

from .const import (
    BACKOFF_INTERVAL,
    DEBOUNCE_SECONDS,
    DEFAULT_SETTINGS,
    HOLD_CONFIRMED_AFTER,
    LEVEL_TOLERANCE,
    MAX_REVERTS,
    MODE_AUTO,
    MODE_MANUAL,
    MODE_MONITOR,
    PLATFORM_HOMEMATIC,
    REFRESH_INTERVAL,
    REFRESH_STEP,
    RETRY_INTERVAL,
    STORAGE_KEY,
    STORAGE_VERSION,
    TICK_SECONDS,
    VERIFY_AFTER,
)
from .floors import async_build_floors
from .heat_source import DEFAULT_CONFIG, HeatSource
from .regulator import PiRegulator, clamp

_LOGGER = logging.getLogger(__name__)


class RoomError(HomeAssistantError):
    """A room can't be saved."""


def _number(value: Any) -> float | None:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def _old_heat_pump(data: dict[str, Any]) -> list[dict[str, Any]]:
    """Convert the single heat pump of version 0.5."""
    old = data.get("heat_pump")
    if not old or not (
        old["heating"]["regulation"]
        or old["hot_water"]["regulation"]
        or old["outdoor_sensor"]
    ):
        return []
    return [{**old, "id": uuid.uuid4().hex, "name": "Heat pump", "kind": "heat_pump"}]


def _replace_entity(value: Any, old: str, new: str) -> Any:
    """Return a copy of a configuration with one entity id replaced."""
    if isinstance(value, dict):
        return {key: _replace_entity(item, old, new) for key, item in value.items()}
    if isinstance(value, list):
        return [_replace_entity(item, old, new) for item in value]
    return new if value == old else value


@dataclass
class ChannelRuntime:
    """What is known about one FALMOT channel since the start."""

    wanted: float | None = None  # level the valve should have
    commanded: float | None = None  # what was sent, can differ by REFRESH_STEP
    last_write: float | None = None
    reverts: int = 0
    revert_counted: bool = False
    error: str | None = None


@dataclass
class RoomRuntime:
    """What is known about one room since the start."""

    regulator: PiRegulator = field(default_factory=PiRegulator)
    last_run: float | None = None
    missing_since: float | None = None
    last_inputs: tuple[Any, ...] | None = None
    target_level: float | None = None
    status: str = "starting"
    force: bool = False


class HeatingController:
    """Hold the configuration and drive the valves."""

    def __init__(self, hass: HomeAssistant) -> None:
        """Initialize the controller."""
        self.hass = hass
        self.rooms: dict[str, dict[str, Any]] = {}
        self.settings: dict[str, float] = dict(DEFAULT_SETTINGS)
        self.views: dict[str, str] = {}
        self.sources: dict[str, HeatSource] = {}
        self.layout_version = 0
        self._store: Store[dict[str, Any]] = Store(hass, STORAGE_VERSION, STORAGE_KEY)
        self._rooms_rt: dict[str, RoomRuntime] = {}
        self._channels_rt: dict[str, ChannelRuntime] = {}
        self._listeners: set[Callable[[], None]] = set()
        self._unsubs: list[Callable[[], None]] = []
        self._unsub_states: Callable[[], None] | None = None
        self._unsub_debounce: Callable[[], None] | None = None
        self._lock = asyncio.Lock()
        self._stopped = False

    # ---------------------------------------------------------------- lifecycle

    async def async_start(self) -> None:
        """Load the configuration and start regulating."""
        if data := await self._store.async_load():
            self.rooms = {room["id"]: room for room in data.get("rooms", [])}
            self.settings.update(data.get("settings", {}))
            self.views = data.get("views", {})
            for config in data.get("sources", _old_heat_pump(data)):
                self.sources[config["id"]] = HeatSource(self.hass, self._notify, config)
            for room_id, integral in data.get("integrals", {}).items():
                if room_id in self.rooms:
                    self._room_rt(room_id).regulator.integral = integral
        self._unsubs.append(
            async_track_time_interval(
                self.hass, self._async_tick, timedelta(seconds=TICK_SECONDS)
            )
        )
        self._unsubs.append(
            self.hass.bus.async_listen(
                er.EVENT_ENTITY_REGISTRY_UPDATED, self._async_entity_renamed
            )
        )
        self._unsubs.append(
            self.hass.bus.async_listen(
                ar.EVENT_AREA_REGISTRY_UPDATED, self._async_area_changed
            )
        )
        for event in (
            ar.EVENT_AREA_REGISTRY_UPDATED,
            fr.EVENT_FLOOR_REGISTRY_UPDATED,
            dr.EVENT_DEVICE_REGISTRY_UPDATED,
            er.EVENT_ENTITY_REGISTRY_UPDATED,
        ):
            self._unsubs.append(self.hass.bus.async_listen(event, self._layout_changed))
        self._track_states()
        self._schedule_run()
        for source in self.sources.values():
            source.async_start()

    @callback
    def _layout_changed(self, _event: Event[Any]) -> None:
        self.layout_version += 1
        self._notify()

    async def async_stop(self) -> None:
        """Stop regulating. The valves keep their last level."""
        self._stopped = True
        for unsub in self._unsubs:
            unsub()
        self._unsubs.clear()
        if self._unsub_states:
            self._unsub_states()
            self._unsub_states = None
        if self._unsub_debounce:
            self._unsub_debounce()
            self._unsub_debounce = None
        for source in self.sources.values():
            await source.async_stop()
        async with self._lock:
            await self._store.async_save(self._data_to_save())
        self._notify()

    @callback
    def async_add_listener(self, listener: Callable[[], None]) -> Callable[[], None]:
        """Call listener whenever something visible changed."""
        self._listeners.add(listener)

        @callback
        def remove() -> None:
            self._listeners.discard(listener)

        return remove

    @callback
    def _notify(self) -> None:
        for listener in list(self._listeners):
            listener()

    # ------------------------------------------------------------ configuration

    def _room_name(self, room: dict[str, Any]) -> str:
        """Return the current name of the room's area.

        Rooms from version 0.2 and rooms whose area was deleted keep their last name.
        """
        area_id = room.get("area_id")
        area = ar.async_get(self.hass).async_get_area(area_id) if area_id else None
        return area.name if area else room["name"]

    @callback
    def _async_area_changed(self, _event: Event[Any]) -> None:
        for room in self.rooms.values():
            room["name"] = self._room_name(room)
        self._store.async_delay_save(self._data_to_save, 1)
        self._notify()

    async def async_save_room(self, data: dict[str, Any]) -> str:
        """Create or update a room and return its id."""
        room_id = data.get("id") or uuid.uuid4().hex
        if data.get("id") and room_id not in self.rooms:
            raise RoomError("This room no longer exists.")
        if data["min_level"] > data["max_level"]:
            raise RoomError("The minimum level is higher than the maximum level.")
        area = ar.async_get(self.hass).async_get_area(data["area_id"])
        if area is None:
            raise RoomError("This area no longer exists in Home Assistant.")
        for other in self.rooms.values():
            if other["id"] == room_id:
                continue
            if other.get("area_id") == area.id:
                raise RoomError(f"{area.name} already has a room.")
            if shared := set(other["channels"]) & set(data["channels"]):
                raise RoomError(
                    f"{', '.join(sorted(shared))} already belongs to "
                    f"{self._room_name(other)}."
                )
        old = self.rooms.get(room_id)
        room = {
            **data,
            "id": room_id,
            "name": area.name,
            "channels": list(dict.fromkeys(data["channels"])),
            "mode": old["mode"] if old else self._initial_mode(data["thermostat"]),
            "manual_level": old["manual_level"] if old else 0,
        }
        if old and (old["thermostat"], old["temperature_sensor"]) != (
            room["thermostat"],
            room["temperature_sensor"],
        ):
            self._rooms_rt.pop(room_id, None)
        self.rooms[room_id] = room
        await self._async_config_changed(room_id)
        return room_id

    def _initial_mode(self, thermostat: str) -> str:
        """Only display rooms whose Homematic thermostat already drives the FALMOT."""
        entry = er.async_get(self.hass).async_get(thermostat)
        if entry and entry.platform == PLATFORM_HOMEMATIC:
            return MODE_MONITOR
        return MODE_AUTO

    async def async_delete_room(self, room_id: str) -> None:
        """Delete a room. Its valves keep their last level."""
        self.rooms.pop(room_id, None)
        self._rooms_rt.pop(room_id, None)
        await self._async_config_changed()

    async def async_set_mode(
        self, room_id: str, mode: str, manual_level: float | None
    ) -> None:
        """Switch a room between auto, manual and monitor."""
        if (room := self.rooms.get(room_id)) is None:
            raise RoomError("This room no longer exists.")
        if mode == MODE_MANUAL and manual_level is None and room["mode"] != MODE_MANUAL:
            # Start where the valve is now instead of jumping to an old value.
            manual_level = self._room_level(room) or 0
        if manual_level is not None:
            room["manual_level"] = round(manual_level)
        if mode != room["mode"]:
            self._room_rt(room_id).regulator.integral = None
        room["mode"] = mode
        await self._async_config_changed(room_id)

    async def async_save_settings(self, settings: dict[str, float]) -> None:
        """Change the global settings."""
        self.settings.update(settings)
        await self._async_config_changed()

    async def async_save_source(self, data: dict[str, Any]) -> str:
        """Create a heat source or change parts of it, and return its id."""
        source_id = data.get("id") or uuid.uuid4().hex
        old = self.sources.get(source_id)
        if data.get("id") and old is None:
            raise RoomError("This heat source no longer exists.")
        if old is None and not data.get("name"):
            raise RoomError("Enter a name.")
        merged = {**(old.config if old else DEFAULT_CONFIG), **data}
        others = [s for key, s in self.sources.items() if key != source_id]
        for other in others:
            taken = {
                other.config[part]["regulation"] for part in ("heating", "hot_water")
            }
            for part in ("heating", "hot_water"):
                regulation = merged[part]["regulation"]
                if regulation and regulation in taken:
                    raise RoomError(
                        f"{regulation} already belongs to {other.config['name']}."
                    )
        if merged["curve_enabled"]:
            check = HeatSource(self.hass, self._notify, merged)
            if not check.curve_entity or not merged["outdoor_sensor"]:
                raise RoomError(
                    "The heating curve needs a heating temperature that can be set "
                    "and an outdoor temperature sensor."
                )
        # An area is heated by one source, the latest choice wins.
        for other in others:
            other.config["areas"] = [
                area for area in other.config["areas"] if area not in merged["areas"]
            ]
        source = old or HeatSource(self.hass, self._notify, {})
        self.sources[source_id] = source
        await source.async_configure({**data, "id": source_id})
        await self._async_config_changed()
        return source_id

    async def async_delete_source(self, source_id: str) -> None:
        """Delete a heat source. It keeps its last temperature."""
        if source := self.sources.pop(source_id, None):
            await source.async_stop()
        await self._async_config_changed()

    async def async_save_views(self, views: dict[str, str]) -> None:
        """Change which temperature is shown for an area."""
        self.views = views
        await self._async_config_changed()

    @callback
    def async_floors(self) -> list[dict[str, Any]]:
        """Return what the floor views show."""
        used: set[str | None] = set()
        for source in self.sources.values():
            used.add(source.config["outdoor_sensor"])
            used.update(source.config["heating"].values())
            used.update(source.config["hot_water"].values())
        return async_build_floors(
            self.hass, list(self.rooms.values()), self.views, used
        )

    async def _async_config_changed(self, force_room: str | None = None) -> None:
        if force_room:
            self._room_rt(force_room).force = True
        used = {entity for room in self.rooms.values() for entity in room["channels"]}
        for entity_id in set(self._channels_rt) - used:
            del self._channels_rt[entity_id]
        self.layout_version += 1
        await self._store.async_save(self._data_to_save())
        self._track_states()
        self._schedule_run()
        self._notify()

    @callback
    def _data_to_save(self) -> dict[str, Any]:
        return {
            "rooms": list(self.rooms.values()),
            "settings": self.settings,
            "views": self.views,
            "sources": [source.config for source in self.sources.values()],
            "integrals": {
                room_id: runtime.regulator.integral
                for room_id, runtime in self._rooms_rt.items()
                if room_id in self.rooms and runtime.regulator.integral is not None
            },
        }

    @callback
    def _async_entity_renamed(self, event: Event[Any]) -> None:
        """Follow a mapped entity when its entity id is changed."""
        old, new = event.data.get("old_entity_id"), event.data.get("entity_id")
        if not old or not new:
            return
        changed = False
        for room in self.rooms.values():
            for key in ("thermostat", "temperature_sensor"):
                if room[key] == old:
                    room[key] = new
                    changed = True
            if old in room["channels"]:
                room["channels"] = [new if e == old else e for e in room["channels"]]
                changed = True
        views = _replace_entity(self.views, old, new)
        if views != self.views:
            self.views = views
            changed = True
        for source in self.sources.values():
            config = _replace_entity(source.config, old, new)
            if config != source.config:
                source.config = config
                source.async_start()
                changed = True
        if changed:
            if old in self._channels_rt:
                self._channels_rt[new] = self._channels_rt.pop(old)
            self._store.async_delay_save(self._data_to_save, 1)
            self._track_states()
            self._notify()

    # ----------------------------------------------------------------- triggers

    @callback
    def _track_states(self) -> None:
        if self._unsub_states:
            self._unsub_states()
            self._unsub_states = None
        entities: set[str] = set()
        for room in self.rooms.values():
            entities.update(room["channels"], [room["thermostat"]])
            if room["temperature_sensor"]:
                entities.add(room["temperature_sensor"])
        if entities:
            self._unsub_states = async_track_state_change_event(
                self.hass, entities, self._async_state_changed
            )

    @callback
    def _async_state_changed(self, _event: Event[Any]) -> None:
        self._notify()
        self._schedule_run()

    @callback
    def _schedule_run(self) -> None:
        if self._unsub_debounce is None and not self._stopped:
            self._unsub_debounce = async_call_later(
                self.hass, DEBOUNCE_SECONDS, self._async_debounced
            )

    async def _async_debounced(self, _now: datetime) -> None:
        self._unsub_debounce = None
        await self.async_run()
        if any(source.status == "disabled" for source in self.sources.values()):
            await self._async_run_sources()

    async def _async_run_sources(self) -> None:
        for source in list(self.sources.values()):
            await source.async_run()

    async def _async_tick(self, _now: datetime) -> None:
        await self._async_run_sources()
        await self.async_run()

    async def async_run(self) -> None:
        """Calculate all rooms once and send the levels that changed."""
        async with self._lock:
            if self._stopped:
                return
            for room in list(self.rooms.values()):
                if self._stopped:
                    return
                await self._async_run_room(room)
            self._store.async_delay_save(self._data_to_save, 300)
        self._notify()

    # -------------------------------------------------------------- calculation

    def _room_rt(self, room_id: str) -> RoomRuntime:
        return self._rooms_rt.setdefault(room_id, RoomRuntime())

    def _state(self, entity_id: str | None) -> State | None:
        state = self.hass.states.get(entity_id) if entity_id else None
        if state is None or state.state == STATE_UNAVAILABLE:
            return None
        return state

    def _temperatures(self, room: dict[str, Any]) -> tuple[float | None, float | None]:
        """Return actual and set temperature in Home Assistant's own unit."""
        thermostat = self._state(room["thermostat"])
        target = (
            _number(thermostat.attributes.get("temperature")) if thermostat else None
        )
        if not room["temperature_sensor"]:
            current = (
                _number(thermostat.attributes.get("current_temperature"))
                if thermostat
                else None
            )
            return current, target
        sensor = self._state(room["temperature_sensor"])
        current = _number(sensor.state) if sensor else None
        if sensor and current is not None:
            system_unit = self.hass.config.units.temperature_unit
            unit = sensor.attributes.get(ATTR_UNIT_OF_MEASUREMENT)
            if unit in (UnitOfTemperature.CELSIUS, UnitOfTemperature.FAHRENHEIT):
                current = TemperatureConverter.convert(current, unit, system_unit)
        return current, target

    def _celsius(self, value: float) -> float:
        return TemperatureConverter.convert(
            value, self.hass.config.units.temperature_unit, UnitOfTemperature.CELSIUS
        )

    @staticmethod
    def _scale(state: State) -> float:
        """Return 100 if the entity counts from 0 to 1 instead of 0 to 100."""
        maximum = _number(state.attributes.get("max"))
        return 100.0 if maximum is not None and maximum <= 1.01 else 1.0

    def _channel_level(self, entity_id: str) -> float | None:
        """Return the reported level in %."""
        state = self._state(entity_id)
        if state is None or state.state == STATE_UNKNOWN:
            return None
        # Not reported by the device yet, only remembered from before a restart.
        if state.attributes.get("value_state") == "restored":
            return None
        level = _number(state.state)
        return None if level is None else clamp(level * self._scale(state), 0, 100)

    def _room_level(self, room: dict[str, Any]) -> float | None:
        levels = [
            level
            for entity_id in room["channels"]
            if (level := self._channel_level(entity_id)) is not None
        ]
        return sum(levels) / len(levels) if levels else None

    def _calculate(self, room: dict[str, Any], runtime: RoomRuntime) -> float | None:
        """Update the room status and return the level the room needs."""
        now = time.monotonic()
        elapsed = min(now - runtime.last_run, 300) if runtime.last_run else 0
        runtime.last_run = now

        if room["mode"] == MODE_MONITOR:
            runtime.status = "monitor"
            return None
        if room["mode"] == MODE_MANUAL:
            runtime.status = "manual"
            return float(room["manual_level"])

        current, target = self._temperatures(room)
        thermostat = self._state(room["thermostat"])
        hvac_mode = thermostat.state if thermostat else None

        # A changed thermostat setting is sent at once, a drifting temperature isn't.
        if thermostat:
            inputs = (hvac_mode, target)
            if runtime.last_inputs is not None and inputs != runtime.last_inputs:
                runtime.force = True
            runtime.last_inputs = inputs

        if thermostat is None or current is None:
            if runtime.missing_since is None:
                runtime.missing_since = now
            if now - runtime.missing_since < self.settings["sensor_timeout"] * 60:
                runtime.status = "sensor_missing"
                return runtime.target_level
            if runtime.status != "emergency":
                runtime.force = True
            runtime.status = "emergency"
            return float(self.settings["emergency_level"])
        runtime.missing_since = None

        if hvac_mode == "cool":
            runtime.status = "cooling"
            return 0.0
        if hvac_mode == "off":
            if self._celsius(current) < self.settings["frost_temperature"]:
                runtime.status = "frost"
                return float(room["max_level"])
            runtime.status = "off"
            return 0.0
        if target is None:
            runtime.status = "no_setpoint"
            return runtime.target_level

        runtime.status = "ok"
        level = runtime.regulator.compute(
            self._celsius(target) - self._celsius(current),
            elapsed,
            proportional_band=self.settings["proportional_band"],
            base_level=self.settings["base_level"],
            reset_time=self.settings["reset_time"],
            max_level=room["max_level"],
        )
        return float(round(clamp(level, room["min_level"], room["max_level"])))

    # ------------------------------------------------------------------ writing

    async def _async_run_room(self, room: dict[str, Any]) -> None:
        runtime = self._room_rt(room["id"])
        level = self._calculate(room, runtime)
        runtime.target_level = level
        force, runtime.force = runtime.force, False
        for entity_id in room["channels"]:
            channel = self._channels_rt.setdefault(entity_id, ChannelRuntime())
            if level is None:
                channel.commanded = channel.wanted = None
                continue
            send = self._level_to_send(entity_id, channel, level, force)
            if send is not None:
                await self._async_write(entity_id, channel, send)

    def _level_to_send(
        self, entity_id: str, channel: ChannelRuntime, target: float, force: bool
    ) -> float | None:
        """Check the reported level and return the level to send, if any."""
        if not entity_id.startswith("number."):
            return None
        reported = self._channel_level(entity_id)
        if reported is None:
            return None

        since_write = (
            math.inf
            if channel.last_write is None
            else time.monotonic() - channel.last_write
        )
        # Repeats the level the valve already has, see REFRESH_INTERVAL.
        refresh = reported > 0 and since_write >= REFRESH_INTERVAL
        lost = (
            channel.commanded is not None
            and abs(reported - channel.commanded) > LEVEL_TOLERANCE
        )
        if lost and since_write >= VERIFY_AFTER and not channel.revert_counted:
            channel.revert_counted = True
            channel.reverts += 1
            if channel.reverts == MAX_REVERTS:
                _LOGGER.warning(
                    "%s does not keep its level: %s %% was sent, %s %% is reported",
                    entity_id,
                    channel.commanded,
                    reported,
                )
        elif not lost and channel.commanded is not None:
            if since_write >= HOLD_CONFIRMED_AFTER and not channel.revert_counted:
                channel.reverts = 0

        if abs(reported - target) <= (0.5 if force else LEVEL_TOLERANCE) and (
            target not in (0.0, 100.0) or abs(reported - target) < 0.5
        ):
            channel.commanded = reported
            if (
                channel.wanted is None
                or abs(channel.wanted - reported) > LEVEL_TOLERANCE
            ):
                channel.wanted = reported
            return channel.wanted if refresh else None
        if force:
            return target
        if channel.reverts >= MAX_REVERTS:
            return target if since_write >= BACKOFF_INTERVAL else None
        if lost:
            return target if since_write >= RETRY_INTERVAL else None
        before = reported if channel.wanted is None else channel.wanted
        changed = abs(target - before) >= self.settings["min_change"] or (
            target != before and target in (0.0, 100.0)
        )
        if changed and since_write >= self.settings["write_interval"] * 60:
            return target
        return before if refresh else None

    async def _async_write(
        self, entity_id: str, channel: ChannelRuntime, level: float
    ) -> None:
        state = self._state(entity_id)
        assert state is not None
        channel.wanted = level
        reported = self._channel_level(entity_id)
        if (
            level > 0
            and reported is not None
            and abs(reported - level) < REFRESH_STEP / 2
        ):
            level += REFRESH_STEP if level < 100 else -REFRESH_STEP
        channel.commanded = level
        channel.last_write = time.monotonic()
        channel.revert_counted = False
        channel.error = None
        try:
            await self.hass.services.async_call(
                "number",
                "set_value",
                {"entity_id": entity_id, "value": level / self._scale(state)},
                blocking=True,
            )
        except (HomeAssistantError, ValueError) as err:
            channel.error = str(err) or type(err).__name__
            _LOGGER.warning("Could not set %s to %s %%: %s", entity_id, level, err)

    # ------------------------------------------------------------------ display

    @callback
    def async_snapshot(self) -> dict[str, Any]:
        """Return everything the panel shows."""
        return {
            "running": not self._stopped,
            "unit": self.hass.config.units.temperature_unit,
            "settings": self.settings,
            "layout_version": self.layout_version,
            "sources": [
                source.async_snapshot()
                for source in sorted(
                    self.sources.values(), key=lambda s: s.config["name"].lower()
                )
            ],
            "rooms": [
                self._room_snapshot(room)
                for room in sorted(
                    self.rooms.values(), key=lambda r: self._room_name(r).lower()
                )
            ],
        }

    def _room_snapshot(self, room: dict[str, Any]) -> dict[str, Any]:
        runtime = self._room_rt(room["id"])
        current, target = self._temperatures(room)
        thermostat = self._state(room["thermostat"])
        return {
            "config": {**room, "name": self._room_name(room)},
            "current_temperature": current,
            "target_temperature": target,
            "hvac_mode": thermostat.state if thermostat else None,
            "level": self._room_level(room),
            "target_level": runtime.target_level,
            "status": runtime.status,
            "channels": [self._channel_snapshot(e) for e in room["channels"]],
        }

    def _channel_snapshot(self, entity_id: str) -> dict[str, Any]:
        channel = self._channels_rt.get(entity_id, ChannelRuntime())
        state = self.hass.states.get(entity_id)
        level = self._channel_level(entity_id)
        if level is None:
            status = "unavailable"
        elif not entity_id.startswith("number."):
            status = "read_only"
        elif channel.error:
            status = "error"
        elif channel.reverts >= MAX_REVERTS:
            status = "not_holding"
        else:
            status = "ok"
        return {
            "entity_id": entity_id,
            "name": state.name if state else entity_id,
            "level": level,
            "commanded": channel.commanded,
            "status": status,
            "error": channel.error,
        }
