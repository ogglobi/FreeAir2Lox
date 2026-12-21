"""Select platform for FreeAir2Lox integration."""
from __future__ import annotations

import logging
from typing import Any

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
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
                # Note: POST requires session auth - would need to implement login flow
                # For now, just log it. Full implementation would use /api/device-control
                break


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
        if mode is not None and mode in OPERATING_MODES:
            return OPERATING_MODES[mode]
        return None

    async def async_select_option(self, option: str) -> None:
        """Change the selected option."""
        for key, val in OPERATING_MODES.items():
            if val == option:
                _LOGGER.info(f"Setting operating mode {key} for device {self.device_id}")
                break