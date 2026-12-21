"""Binary sensor platform for FreeAir2Lox integration."""
from __future__ import annotations

import logging
from typing import Any

from homeassistant.components.binary_sensor import BinarySensorEntity, BinarySensorDeviceClass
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
    """Set up FreeAir2Lox binary sensors based on a config entry."""
    coordinator: FreeAir2LoxCordinator = hass.data[DOMAIN][entry.entry_id]

    entities: list[FreeAir2LoxErrorBinarySensor | FreeAir2LoxFilterBinarySensor] = []
    
    for device_id in coordinator.devices.keys():
        entities.append(FreeAir2LoxErrorBinarySensor(coordinator, device_id))
        entities.append(FreeAir2LoxFilterBinarySensor(coordinator, device_id))

    async_add_entities(entities)


class FreeAir2LoxErrorBinarySensor(FreeAir2LoxEntity, BinarySensorEntity):
    """Representation of an error binary sensor."""

    _attr_device_class = BinarySensorDeviceClass.PROBLEM
    _attr_icon = "mdi:alert-circle"

    def __init__(self, coordinator: FreeAir2LoxCordinator, device_id: str) -> None:
        """Initialize the binary sensor."""
        super().__init__(coordinator, device_id)
        self._attr_name = f"{device_id.replace('_', ' ').title()} Fehler"
        self._attr_unique_id = f"{DOMAIN}_{device_id}_has_errors"

    @property
    def is_on(self) -> bool:
        """Return true if error."""
        return self._device_data.get("last_data", {}).get("has_errors", False)


class FreeAir2LoxFilterBinarySensor(FreeAir2LoxEntity, BinarySensorEntity):
    """Representation of a filter status binary sensor."""

    _attr_device_class = None  # No standard device class for filters
    _attr_icon = "mdi:filter"

    def __init__(self, coordinator: FreeAir2LoxCordinator, device_id: str) -> None:
        """Initialize the binary sensor."""
        super().__init__(coordinator, device_id)
        self._attr_name = f"{device_id.replace('_', ' ').title()} Filter voll"
        self._attr_unique_id = f"{DOMAIN}_{device_id}_filter_full"

    @property
    def is_on(self) -> bool:
        """Return true if filter is full."""
        return bool(self._device_data.get("last_data", {}).get("extract_filter_ful", False))