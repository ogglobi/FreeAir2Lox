"""Config flow for FreeAir2Lox integration."""
from __future__ import annotations

import logging
from typing import Any

import aiohttp
import voluptuous as vol
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_API_KEY, CONF_HOST
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

# Schema with descriptions for better UX
STEP_USER_DATA_SCHEMA = vol.Schema(
    {
        vol.Required(
            CONF_HOST, 
            description={"suggested_value": "192.168.10.214"}
        ): str,
        vol.Required(
            CONF_API_KEY,
            description={"suggested_value": ""}
        ): str,
    }
)

# Descriptions shown in the UI
DESCRIPTIONS = {
    "title": "FreeAir2Lox Verbindung einrichten",
    "description": (
        "Gib die IP-Adresse deines FreeAir2Lox Containers und den API-Key ein.\n\n"
        "**Host:** Die IP-Adresse deines Containers (z.B. 192.168.10.214)\n\n"
        "**API-Key:** Findest du in der FreeAir2Lox Web-UI unter "
        "Loxone → Server verwalten, oder in der Browser-Konsole mit:\n"
        "`fetch('/api/auth/get-api-key').then(r=>r.json()).then(d=>console.log(d.api_key))`"
    ),
}


class FreeAir2LoxConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for FreeAir2Lox."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the initial step."""
        errors: dict[str, str] = {}

        if user_input is not None:
            host = user_input[CONF_HOST]
            api_key = user_input[CONF_API_KEY]

            # Test connection
            session = async_get_clientsession(self.hass)
            url = f"http://{host}/api/status"
            headers = {"Authorization": f"Bearer {api_key}"}

            try:
                async with session.get(url, headers=headers, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        _LOGGER.info(f"Connected to FreeAir2Lox at {host}: {data}")
                        
                        # Create entry
                        return self.async_create_entry(
                            title=f"FreeAir2Lox ({host})",
                            data=user_input,
                        )
                    elif resp.status == 401:
                        errors["base"] = "invalid_auth"
                    else:
                        errors["base"] = "cannot_connect"
            except aiohttp.ClientError:
                errors["base"] = "cannot_connect"
            except Exception:  # noqa: BLE001
                _LOGGER.exception("Unexpected exception")
                errors["base"] = "unknown"

        return self.async_show_form(
            step_id="user",
            data_schema=STEP_USER_DATA_SCHEMA,
            errors=errors,
            description_placeholders=DESCRIPTIONS,
        )