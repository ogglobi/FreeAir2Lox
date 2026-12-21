"""Select platform for FreeAir2Lox integration."""
from __future__ import annotations

import logging
from typing import Any

import aiohttp
from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import FreeAir2LoxCordinator, FreeAir2LoxEntity
from .const import DOMAIN, COMFORT_LEVELS, OPERATING_MODES

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up FreeAir2Lox select entities based on a config entry."""
    coordinator: FreeAir2LoxCordinator = hass.data[DOMAIN][entry.entry_id]

    entities: list[FreeAir2LoxComfortSelect | FreeAir2LoxModeSelect] = []
    
    for device_id in coordinator.devices.keys():
        entities.append(FreeAir2LoxComfortSelect(coordinator, device_id))
        entities.append(FreeAir2LoxModeSelect(coordinator, device_id))

    async_add_entities(entities)


class FreeAir2LoxComfortSelect(FreeAir2LoxEntity, SelectEntity):
    """Representation of a comfort level select entity."""

    _attr_options = list(COMFORT_LEVELS.values())
    _attr_icon = "mdi:fan-speed"

    def __init__(self, coordinator: FreeAir2LoxCordinator, device_id: str) -> None:
        """Initialize the select entity."""
        super().__init__(coordinator, device_id)
        self._attr_name = f"{device_id.replace('_', ' ').title()} Komfort-Level"
        self._attr_unique_id = f"{DOMAIN}_{device_id}_comfort_level"

    @property
    def current_option(self) -> str | None:
        """Return the current selected option."""
        level = self._device_data.get("last_data", {}).get("comfort_level")
        if level is not None and level in COMFORT_LEVELS:
            return COMFORT_LEVELS[level]
        return None

    async def async_select_option(self, option: str) -> None:
        """Change the selected option."""
        # Reverse lookup: find key for this value
        for key, val in COMFORT_LEVELS.items():
            if val == option:
                _LOGGER.info(f"Setting comfort level {key} for device {self.device_id}")
                await self._send_command(comfort_level=key)
                break

    async def _send_command(self, comfort_level: int | None = None, operating_mode: int | None = None) -> bool:
        """Send command to FreeAir2Lox API."""
        host = self.coordinator.host
        api_key = self.coordinator.api_key
        session = self.coordinator.session
        
        url = f"http://{host}/api/device-control"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        payload: dict[str, Any] = {"device_id": self.device_id}
        if comfort_level is not None:
            payload["comfort_level"] = comfort_level
        if operating_mode is not None:
            payload["operating_mode"] = operating_mode
        
        try:
            async with session.post(url, json=payload, headers=headers, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    if data.get("success"):
                        _LOGGER.info(f"✅ Command sent successfully to {self.device_id}")
                        return True
                    else:
                        _LOGGER.error(f"Command failed: {data.get('error')}")
                        return False
                else:
                    _LOGGER.error(f"HTTP error {resp.status}: {await resp.text()}")
                    return False
        except Exception as err:
            _LOGGER.error(f"Error sending command: {err}")
            return False


class FreeAir2LoxModeSelect(FreeAir2LoxEntity, SelectEntity):
    """Representation of an operating mode select entity."""

    _attr_options = list(OPERATING_MODES.values())
    _attr_icon = "mdi:cog-transfer"

    def __init__(self, coordinator: FreeAir2LoxCordinator, device_id: str) -> None:
        """Initialize the select entity."""
        super().__init__(coordinator, device_id)
        self._attr_name = f"{device_id.replace('_', ' ').title()} Betriebsmodus"
        self._attr_unique_id = f"{DOMAIN}_{device_id}_operating_mode"

    @property
    def current_option(self) -> str | None:
        """Return the current selected option."""
        mode = self._device_data.get("last_data", {}).get("operating_mode")
        # Map mode 0 to 1 (both mean Comfort in FreeAir)
        if mode == 0:
            mode = 1
        if mode is not None and mode in OPERATING_MODES:
            return OPERATING_MODES[mode]
        return None

    async def async_select_option(self, option: str) -> None:
        """Change the selected option."""
        for key, val in OPERATING_MODES.items():
            if val == option:
                _LOGGER.info(f"Setting operating mode {key} for device {self.device_id}")
                await self._send_command(operating_mode=key)
                break

    async def _send_command(self, comfort_level: int | None = None, operating_mode: int | None = None) -> bool:
        """Send command to FreeAir2Lox API."""
        host = self.coordinator.host
        api_key = self.coordinator.api_key
        session = self.coordinator.session
        
        url = f"http://{host}/api/device-control"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        payload: dict[str, Any] = {"device_id": self.device_id}
        if comfort_level is not None:
            payload["comfort_level"] = comfort_level
        if operating_mode is not None:
            payload["operating_mode"] = operating_mode
        
        try:
            async with session.post(url, json=payload, headers=headers, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    if data.get("success"):
                        _LOGGER.info(f"✅ Command sent successfully to {self.device_id}")
                        return True
                    else:
                        _LOGGER.error(f"Command failed: {data.get('error')}")
                        return False
                else:
                    _LOGGER.error(f"HTTP error {resp.status}: {await resp.text()}")
                    return False
        except Exception as err:
            _LOGGER.error(f"Error sending command: {err}")
            return False