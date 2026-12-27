"""Regulate HmIP-FALMOT floor heating channels with Bosch SHC thermostats."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from homeassistant.components import frontend, panel_custom
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.storage import Store
from homeassistant.helpers.typing import ConfigType
from homeassistant.loader import async_get_integration

from . import websocket
from .const import (
    DOMAIN,
    OLD_DOMAIN,
    PANEL_ELEMENT,
    PANEL_URL,
    STATIC_URL,
    STORAGE_KEY,
    STORAGE_VERSION,
)
from .controller import HeatingController

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Register what lives as long as Home Assistant runs."""
    websocket.async_register(hass)
    await hass.http.async_register_static_paths(
        [StaticPathConfig(STATIC_URL, str(Path(__file__).parent / "frontend"), False)]
    )
    return True


async def _async_import_old_rooms(hass: HomeAssistant) -> None:
    """Take over rooms and settings saved under the old domain, once."""
    store: Store[dict[str, Any]] = Store(hass, STORAGE_VERSION, STORAGE_KEY)
    if await store.async_load() is not None:
        return
    old_store: Store[dict[str, Any]] = Store(hass, STORAGE_VERSION, OLD_DOMAIN)
    if (data := await old_store.async_load()) is None:
        return
    if "base_level" not in data.get("settings", {}):
        # Version 0.1 used a different rule, its values would heat far too weakly.
        data = {**data, "settings": {}, "integrals": {}}
    await store.async_save(data)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Start the controller and add the panel to the sidebar."""
    await _async_import_old_rooms(hass)
    if any(
        old.disabled_by is None for old in hass.config_entries.async_entries(OLD_DOMAIN)
    ):
        # Both would set the same valves. Home Assistant retries by itself.
        raise ConfigEntryNotReady(
            "Your rooms were imported. Delete the old integration "
            "'Floor Heating Rooms' to start"
        )

    controller = HeatingController(hass)
    await controller.async_start()
    hass.data[DOMAIN] = controller

    integration = await async_get_integration(hass, DOMAIN)
    await panel_custom.async_register_panel(
        hass,
        frontend_url_path=PANEL_URL,
        webcomponent_name=PANEL_ELEMENT,
        module_url=f"{STATIC_URL}/panel.js?v={integration.version}",
        sidebar_title="Central Heating",
        sidebar_icon="mdi:heating-coil",
        require_admin=False,
    )
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Stop the controller and remove the panel."""
    frontend.async_remove_panel(hass, PANEL_URL)
    controller: HeatingController = hass.data.pop(DOMAIN)
    await controller.async_stop()
    return True


async def async_remove_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Delete the stored rooms together with the integration."""
    await Store(hass, STORAGE_VERSION, STORAGE_KEY).async_remove()
