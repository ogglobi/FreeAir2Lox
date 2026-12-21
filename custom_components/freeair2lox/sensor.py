"""Sensor platform for FreeAir2Lox integration."""
from __future__ import annotations

import logging
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import FreeAir2LoxCordinator, FreeAir2LoxEntity
from .const import DOMAIN, SENSOR_DESCRIPTIONS

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up FreeAir2Lox sensors based on a config entry."""
    coordinator: FreeAir2LoxCordinator = hass.data[DOMAIN][entry.entry_id]

    entities: list[FreeAir2LoxSensor] = []
    
    # Create sensor for each device and each available sensor type
    for device_id, device_data in coordinator.devices.items():
        last_data = device_data.get("last_data", {})
        
        for field, desc in SENSOR_DESCRIPTIONS.items():
            if field in last_data:
                entities.append(
                    FreeAir2LoxSensor(
                        coordinator=coordinator,
                        device_id=device_id,
                        field=field,
                        description=desc,
                    )
                )

    async_add_entities(entities)


class FreeAir2LoxSensor(FreeAir2LoxEntity, SensorEntity):
    """Representation of a FreeAir2Lox sensor."""

    _attr_should_poll = False

    def __init__(
        self,
        coordinator: FreeAir2LoxCordinator,
        device_id: str,
        field: str,
        description: dict[str, Any],
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator, device_id)
        
        self._field = field
        self._attr_name = f"{device_id.replace('_', ' ').title()} {description['name']}"
        self._attr_unique_id = f"{DOMAIN}_{device_id}_{field}"
        self._attr_native_unit_of_measurement = description.get("unit")
        self._attr_icon = description.get("icon")
        
        # Set device class if provided
        dc = description.get("device_class")
        if dc:
            self._attr_device_class = SensorDeviceClass(dc)

    @property
    def native_value(self) -> Any:
        """Return the state of the sensor."""
        return self._device_data.get("last_data", {}).get(self._field)