"""Number platform for FreeAir2Lox integration."""
from __future__ import annotations

import logging
from typing import Any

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