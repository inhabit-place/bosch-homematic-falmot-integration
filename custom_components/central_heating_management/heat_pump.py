"""Set the heating temperature of a heat pump from the outdoor temperature."""

from __future__ import annotations

import asyncio
import copy
import logging
import math
import time
from collections.abc import Callable
from typing import Any

from homeassistant.const import STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import Event, HomeAssistant, State, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.event import async_track_state_change_event

_LOGGER = logging.getLogger(__name__)

RETRY_SECONDS = 300

# Steps from cold to warm. A step applies while it is colder than "below" and not
# colder than the step before. The last one has no upper limit.
DEFAULT_CURVE: list[dict[str, Any]] = [
    {"below": -15, "temperature": 45, "hvac_mode": "heat"},
    {"below": -10, "temperature": 40, "hvac_mode": "heat"},
    {"below": -5, "temperature": 38, "hvac_mode": "heat"},
    {"below": 0, "temperature": 36, "hvac_mode": "heat"},
    {"below": 5, "temperature": 35, "hvac_mode": "heat"},
    {"below": 10, "temperature": 32, "hvac_mode": "heat"},
    {"below": 15, "temperature": 29, "hvac_mode": "heat"},
    {"below": None, "temperature": 27, "hvac_mode": "auto"},
]

_CIRCUIT: dict[str, str | None] = {"regulation": None, "actual": None, "target": None}
DEFAULT_CONFIG: dict[str, Any] = {
    "heating": _CIRCUIT,
    "hot_water": _CIRCUIT,
    "outdoor_sensor": None,
    "curve_enabled": False,
    "curve": DEFAULT_CURVE,
}


def curve_step(curve: list[dict[str, Any]], outdoor: float) -> int:
    """Return the index of the step for an outdoor temperature."""
    for index, step in enumerate(curve):
        if step["below"] is None or outdoor < step["below"]:
            return index
    return len(curve) - 1


class HeatPump:
    """Hold the selected heat pump entities and apply the heating curve."""

    def __init__(self, hass: HomeAssistant, notify: Callable[[], None]) -> None:
        """Initialize."""
        self.hass = hass
        self.config: dict[str, Any] = copy.deepcopy(DEFAULT_CONFIG)
        self._notify = notify
        self._unsub: Callable[[], None] | None = None
        self._lock = asyncio.Lock()
        self._last_outdoor: float | None = None
        self._pending = True
        self._last_try: float | None = None
        self._stopped = False
        self.status = "disabled"
        self.error: str | None = None

    def load(self, config: dict[str, Any]) -> None:
        """Take over a saved configuration."""
        self.config = {**copy.deepcopy(DEFAULT_CONFIG), **config}

    @callback
    def async_start(self) -> None:
        """Follow the outdoor sensor and the heating."""
        if self._unsub:
            self._unsub()
            self._unsub = None
        entities = [
            entity
            for entity in (
                self.config["outdoor_sensor"],
                self.config["heating"]["regulation"],
            )
            if entity
        ]
        if entities:
            self._unsub = async_track_state_change_event(
                self.hass, entities, self._async_state_changed
            )

    async def async_stop(self) -> None:
        """Stop. The heat pump keeps its last temperature."""
        self._stopped = True
        if self._unsub:
            self._unsub()
            self._unsub = None
        async with self._lock:
            pass

    async def async_configure(self, config: dict[str, Any]) -> None:
        """Change the configuration."""
        self.config = {**self.config, **config}
        self._pending = True
        self._last_try = None
        self.error = None
        self.async_start()
        await self.async_run()

    async def _async_state_changed(self, event: Event[Any]) -> None:
        old, new = event.data["old_state"], event.data["new_state"]
        if (
            event.data["entity_id"] == self.config["heating"]["regulation"]
            and new is not None
            and new.state != "off"
            and (old is None or old.state == "off")
        ):
            self._pending = True  # switched on again
        await self.async_run()

    def _state(self, entity_id: str | None) -> State | None:
        state = self.hass.states.get(entity_id) if entity_id else None
        if state is None or state.state in (STATE_UNAVAILABLE, STATE_UNKNOWN):
            return None
        return state

    def outdoor(self) -> float | None:
        """Return the outdoor temperature."""
        state = self._state(self.config["outdoor_sensor"])
        try:
            value = float(state.state) if state else None
        except ValueError:
            return None
        return value if value is not None and math.isfinite(value) else None

    async def async_run(self) -> None:
        """Apply the curve if the outdoor temperature changed."""
        async with self._lock:
            if self._stopped:
                return
            self.status = await self._async_apply()
        self._notify()

    async def _async_apply(self) -> str:
        if not self.config["curve_enabled"]:
            return "disabled"
        entity_id = self.config["heating"]["regulation"]
        if not entity_id or not self.config["outdoor_sensor"]:
            return "not_configured"
        if (outdoor := self.outdoor()) is None:
            return "no_outdoor"
        if outdoor != self._last_outdoor:
            self._last_outdoor = outdoor
            self._pending = True
            self._last_try = None
        if (heating := self._state(entity_id)) is None:
            return "unavailable"
        if heating.state == "off":
            # Somebody switched the heating off. That is not for the curve to undo.
            return "off"
        if not self._pending:
            return "error" if self.error else "ok"

        step = self.config["curve"][curve_step(self.config["curve"], outdoor)]
        if (
            heating.state == step["hvac_mode"]
            and heating.attributes.get("temperature") == step["temperature"]
        ):
            self._pending = False
            self.error = None
            return "ok"
        now = time.monotonic()
        if self._last_try is not None and now - self._last_try < RETRY_SECONDS:
            return "error" if self.error else "ok"
        self._last_try = now
        try:
            await self.hass.services.async_call(
                "climate",
                "set_temperature",
                {
                    "entity_id": entity_id,
                    "hvac_mode": step["hvac_mode"],
                    "temperature": step["temperature"],
                },
                blocking=True,
            )
        except (HomeAssistantError, ValueError) as err:
            self.error = str(err) or type(err).__name__
            _LOGGER.warning("Could not set %s: %s", entity_id, err)
            return "error"
        self._pending = False
        self.error = None
        return "ok"

    @callback
    def async_snapshot(self) -> dict[str, Any]:
        """Return what the panel shows."""
        outdoor = self.outdoor()
        return {
            "config": self.config,
            "status": self.status,
            "error": self.error,
            "outdoor": outdoor,
            "step": None
            if outdoor is None
            else curve_step(self.config["curve"], outdoor),
        }
