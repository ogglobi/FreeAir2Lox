"""Number platform for FreeAir2Lox integration."""
from __future__ import annotations

import logging
from typing import Any

import aiohttp
from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import FreeAir2LoxCordinator, FreeAir2LoxEntity
from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up FreeAir2Lox number entities based on a config entry."""
    coordinator: FreeAir2LoxCordinator = hass.data[DOMAIN][entry.entry_id]

    entities: list[FreeAir2LoxFanSpeedNumber] = []
    
    for device_id in coordinator.devices.keys():
        entities.append(FreeAir2LoxFanSpeedNumber(coordinator, device_id))

    async_add_entities(entities)


class FreeAir2LoxFanSpeedNumber(FreeAir2LoxEntity, NumberEntity):
    """Representation of a fan speed number entity."""

    _attr_native_min_value = 0
    _attr_native_max_value = 5
    _attr_native_step = 1
    _attr_mode = NumberMode.SLIDER
    _attr_icon = "mdi:fan"

    def __init__(self, coordinator: FreeAir2LoxCordinator, device_id: str) -> None:
        """Initialize the number entity."""
        super().__init__(coordinator, device_id)
        self._attr_name = f"{device_id.replace('_', ' ').title()} Lüfterstufe"
        self._attr_unique_id = f"{DOMAIN}_{device_id}_fan_speed"

    @property
    def native_value(self) -> float | None:
        """Return the current value."""
        speed = self._device_data.get("last_data", {}).get("fan_speed")
        return float(speed) if speed is not None else None

    async def async_set_native_value(self, value: float) -> None:
        """Set new value."""
        _LOGGER.info(f"Setting fan speed {value} for device {self.device_id}")
        await self._send_fan_speed(int(value))

    async def _send_fan_speed(self, fan_speed: int) -> bool:
        """Send fan speed command to FreeAir2Lox API."""
        host = self.coordinator.host
        api_key = self.coordinator.api_key
        session = self.coordinator.session
        
        url = f"http://{host}/api/device-control"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        payload: dict[str, Any] = {
            "device_id": self.device_id,
            "fan_speed": fan_speed
        }
        
        try:
            async with session.post(url, json=payload, headers=headers, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    if data.get("success"):
                        _LOGGER.info(f"✅ Fan speed command sent successfully to {self.device_id}")
                        return True
                    else:
                        _LOGGER.error(f"Command failed: {data.get('error')}")
                        return False
                else:
                    _LOGGER.error(f"HTTP error {resp.status}: {await resp.text()}")
                    return False
        except Exception as err:
            _LOGGER.error(f"Error sending fan speed command: {err}")
            return False