"""Constants for Central Heating Management."""

from __future__ import annotations

from typing import Final

DOMAIN: Final = "central_heating_management"
NAME: Final = "Central Heating Management"
OLD_DOMAIN: Final = "floor_heating_rooms"  # up to version 0.3
PANEL_URL: Final = "central-heating"
PANEL_ELEMENT: Final = "central-heating-management-panel"
STATIC_URL: Final = "/central_heating_management_static"

STORAGE_KEY: Final = DOMAIN
STORAGE_VERSION: Final = 1

PLATFORM_BOSCH: Final = "bosch_shc"
PLATFORM_HOMEMATIC: Final = "homematicip_local"

MODE_AUTO: Final = "auto"  # level follows the thermostat
MODE_MANUAL: Final = "manual"  # fixed level
MODE_MONITOR: Final = "monitor"  # display only, never writes
MODES: Final = (MODE_AUTO, MODE_MANUAL, MODE_MONITOR)

# Global settings. The first three reproduce what HmIP wall thermostats do with a
# FALMOT: fully open 0.8 K below the set temperature, 20 % at it, closed 0.2 K above.
DEFAULT_SETTINGS: Final[dict[str, float]] = {
    "proportional_band": 1.0,  # K of error that changes the level by 100 %
    "base_level": 20,  # % when the room has exactly the set temperature
    "reset_time": 0,  # minutes, 0 switches the slow correction off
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
RETRY_INTERVAL: Final = 120  # s before a lost level is sent again
MAX_REVERTS: Final = 5  # lost levels in a row until the channel is flagged
BACKOFF_INTERVAL: Final = 600  # s between automatic writes to a flagged channel

# A FALMOT without a wall thermostat closes the valve about 770 s after the last
# level it received (seen on firmware 1.6.2). Refreshing every 300 s leaves room for
# one refresh to get lost.
REFRESH_INTERVAL: Final = 300
# The Homematic integration does not send a value that is already set, so a refresh
# has to differ a little.
REFRESH_STEP: Final = 0.5  # %
