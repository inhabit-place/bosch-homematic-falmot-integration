"""Constants for Floor Heating Rooms."""

from __future__ import annotations

from typing import Final

DOMAIN: Final = "floor_heating_rooms"
PANEL_URL: Final = "floor-heating"
PANEL_ELEMENT: Final = "floor-heating-rooms-panel"
STATIC_URL: Final = "/floor_heating_rooms_static"

STORAGE_KEY: Final = DOMAIN
STORAGE_VERSION: Final = 1

PLATFORM_BOSCH: Final = "bosch_shc"
PLATFORM_HOMEMATIC: Final = "homematicip_local"

MODE_AUTO: Final = "auto"  # level follows the thermostat
MODE_MANUAL: Final = "manual"  # fixed level
MODE_MONITOR: Final = "monitor"  # display only, never writes
MODES: Final = (MODE_AUTO, MODE_MANUAL, MODE_MONITOR)

# Global settings. 5 K / 240 min is a slow tuning that suits water floor heating.
DEFAULT_SETTINGS: Final[dict[str, float]] = {
    "proportional_band": 5.0,  # K of error that alone opens the valve to 100 %
    "reset_time": 240,  # minutes, 0 switches the integral part off
    "min_change": 5,  # %, smaller changes are not sent
    "write_interval": 10,  # minutes between two regular writes per channel
    "sensor_timeout": 30,  # minutes without a temperature before falling back
    "emergency_level": 15,  # % used after sensor_timeout
    "frost_temperature": 6.0,  # °C, opens the valves although the room is off
}

TICK_SECONDS: Final = 60
DEBOUNCE_SECONDS: Final = 2

# Verifying that a channel keeps the level it was given.
LEVEL_TOLERANCE: Final = 2.0  # %
VERIFY_AFTER: Final = 120  # s after a write until the reported level must match
HOLD_CONFIRMED_AFTER: Final = 300  # s with a matching level until it counts as held
RETRY_INTERVAL: Final = 300  # s before a lost level is sent again
MAX_REVERTS: Final = 3  # lost levels in a row until the channel is flagged
BACKOFF_INTERVAL: Final = 3600  # s between automatic writes to a flagged channel
