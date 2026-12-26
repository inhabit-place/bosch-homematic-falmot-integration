"""Config flow for Floor Heating Rooms."""

from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult

from .const import DOMAIN


class FloorHeatingConfigFlow(ConfigFlow, domain=DOMAIN):
    """Add the integration. Rooms are configured in the panel."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask for confirmation."""
        if user_input is not None:
            return self.async_create_entry(title="Floor Heating Rooms", data={})
        return self.async_show_form(step_id="user")
