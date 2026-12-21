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

# Step 1: Host + API Key
STEP_USER_DATA_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_HOST): str,
        vol.Required(CONF_API_KEY): str,
    }
)


class FreeAir2LoxConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for FreeAir2Lox."""

    VERSION = 1

    def __init__(self):
        """Initialize the config flow."""
        self._host: str | None = None
        self._api_key: str | None = None
        self._devices: list[dict] = []

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the initial step - Host + API Key."""
        errors: dict[str, str] = {}

        if user_input is not None:
            host = user_input[CONF_HOST]
            api_key = user_input[CONF_API_KEY]

            # Test connection and fetch devices
            session = async_get_clientsession(self.hass)
            
            try:
                # Test status endpoint
                url = f"http://{host}/api/status"
                headers = {"Authorization": f"Bearer {api_key}"}
                
                async with session.get(url, headers=headers, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                    if resp.status == 401:
                        errors["base"] = "invalid_auth"
                        return self.async_show_form(
                            step_id="user",
                            data_schema=STEP_USER_DATA_SCHEMA,
                            errors=errors,
                            description_placeholders={
                                "host_hint": "Die IP-Adresse deines FreeAir2Lox Containers (z.B. 192.168.10.214)",
                                "key_hint": "Klicke auf den API-Key Button oben rechts in der FreeAir2Lox Web-UI",
                            },
                        )
                    elif resp.status != 200:
                        errors["base"] = "cannot_connect"
                        return self.async_show_form(
                            step_id="user",
                            data_schema=STEP_USER_DATA_SCHEMA,
                            errors=errors,
                            description_placeholders={
                                "host_hint": "Die IP-Adresse deines FreeAir2Lox Containers (z.B. 192.168.10.214)",
                                "key_hint": "Klicke auf den API-Key Button oben rechts in der FreeAir2Lox Web-UI",
                            },
                        )
                    
                    # Connection successful - fetch devices
                    self._host = host
                    self._api_key = api_key
                    
                    devices_url = f"http://{host}/api/devices"
                    async with session.get(devices_url, headers=headers, timeout=aiohttp.ClientTimeout(total=10)) as dev_resp:
                        if dev_resp.status == 200:
                            data = await dev_resp.json()
                            self._devices = data.get("devices", [])
                            _LOGGER.info(f"Fetched {len(self._devices)} devices from FreeAir2Lox")
                            
                            # Go to device selection step
                            return await self.async_step_select_devices()
                        else:
                            # No devices endpoint, create entry with all devices
                            return self.async_create_entry(
                                title=f"FreeAir2Lox ({host})",
                                data={
                                    CONF_HOST: host,
                                    CONF_API_KEY: api_key,
                                    "selected_devices": [],  # Empty = all devices
                                },
                            )
                            
            except aiohttp.ClientError as err:
                _LOGGER.error(f"Connection error: {err}")
                errors["base"] = "cannot_connect"
            except Exception:  # noqa: BLE001
                _LOGGER.exception("Unexpected exception")
                errors["base"] = "unknown"

        return self.async_show_form(
            step_id="user",
            data_schema=STEP_USER_DATA_SCHEMA,
            errors=errors,
            description_placeholders={
                "host_hint": "Die IP-Adresse deines FreeAir2Lox Containers (z.B. 192.168.10.214)",
                "key_hint": "Klicke auf den API-Key Button oben rechts in der FreeAir2Lox Web-UI",
            },
        )

    async def async_step_select_devices(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle device selection step."""
        if user_input is not None:
            # Get selected devices
            selected = [k for k, v in user_input.items() if v]
            
            # Create entry with selected devices
            return self.async_create_entry(
                title=f"FreeAir2Lox ({self._host})",
                data={
                    CONF_HOST: self._host,
                    CONF_API_KEY: self._api_key,
                    "selected_devices": selected,
                },
            )

        # Build schema with checkboxes for each device
        if not self._devices:
            # No devices found, create entry anyway
            return self.async_create_entry(
                title=f"FreeAir2Lox ({self._host})",
                data={
                    CONF_HOST: self._host,
                    CONF_API_KEY: self._api_key,
                    "selected_devices": [],
                },
            )

        # Create schema with all devices as optional checkboxes
        schema_dict = {}
        for device in self._devices:
            device_id = device.get("id", "")
            schema_dict[vol.Optional(device_id, default=False)] = bool

        return self.async_show_form(
            step_id="select_devices",
            data_schema=vol.Schema(schema_dict),
            description_placeholders={
                "device_count": str(len(self._devices)),
                "hint": "Waehle aus, welche Geraete in Home Assistant angezeigt werden sollen.",
            },
        )
