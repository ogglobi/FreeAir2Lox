"""Support for FreeAir2Lox ventilation systems via REST API."""
from __future__ import annotations

import asyncio
import logging
from datetime import timedelta
from typing import Any

import aiohttp
from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_API_KEY, CONF_HOST, Platform
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.entity import DeviceInfo, EntityCategory
from homeassistant.helpers.update_coordinator import (
    CoordinatorEntity,
    DataUpdateCoordinator,
    UpdateFailed,
)

from .const import DOMAIN, SCAN_INTERVAL

_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[Platform] = [Platform.SENSOR, Platform.SELECT, Platform.NUMBER, Platform.BINARY_SENSOR]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up FreeAir2Lox from a config entry."""
    host = entry.data[CONF_HOST]
    api_key = entry.data[CONF_API_KEY]
    selected_devices = entry.data.get("selected_devices", [])  # Empty = all devices

    session = async_get_clientsession(hass)
    coordinator = FreeAir2LoxCordinator(hass, host, api_key, session, selected_devices)

    await coordinator.async_config_entry_first_refresh()

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id)
    return unload_ok


class FreeAir2LoxCordinator(DataUpdateCoordinator):
    """Coordinator to fetch data from FreeAir2Lox."""

    def __init__(
        self,
        hass: HomeAssistant,
        host: str,
        api_key: str,
        session: aiohttp.ClientSession,
        selected_devices: list[str] | None = None,
    ) -> None:
        """Initialize coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=SCAN_INTERVAL),
        )
        self.host = host
        self.api_key = api_key
        self.session = session
        self._devices: dict[str, dict[str, Any]] = {}
        self._selected_devices = selected_devices or []  # Empty = all devices

    async def _async_update_data(self) -> dict[str, Any]:
        """Fetch data from API."""
        url = f"http://{self.host}/api/devices"
        headers = {"Authorization": f"Bearer {self.api_key}"}

        try:
            async with self.session.get(url, headers=headers, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                if resp.status != 200:
                    raise UpdateFailed(f"Error fetching data: {resp.status}")
                data = await resp.json()
                
                # Filter devices if selection is active
                all_devices = {dev["id"]: dev for dev in data if dev.get("last_data")}
                
                if self._selected_devices:
                    # Only keep selected devices
                    self._devices = {
                        dev_id: dev 
                        for dev_id, dev in all_devices.items() 
                        if dev_id in self._selected_devices
                    }
                else:
                    # No selection = all devices
                    self._devices = all_devices
                
                _LOGGER.debug(f"FreeAir2Lox: {len(self._devices)} devices active (selected: {self._selected_devices or 'all'})")
                return data
        except aiohttp.ClientError as err:
            raise UpdateFailed(f"Error communicating with API: {err}") from err

    @property
    def devices(self) -> dict[str, dict[str, Any]]:
        """Return known devices."""
        return self._devices


class FreeAir2LoxEntity(CoordinatorEntity):
    """Base entity for FreeAir2Lox."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: FreeAir2LoxCordinator, device_id: str) -> None:
        """Initialize entity."""
        super().__init__(coordinator)
        self.device_id = device_id
        self._device_data = coordinator.devices.get(device_id, {})
        
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, device_id)},
            name=device_id.replace("_", " ").title(),
            manufacturer="FreeAir",
            model="FreeAir 100",
        )

    @callback
    def _handle_coordinator_update(self) -> None:
        """Handle updated data from the coordinator."""
        self._device_data = self.coordinator.devices.get(self.device_id, {})
        self.async_write_ha_state()

    @property
    def available(self) -> bool:
        """Return if entity is available."""
        return bool(self._device_data) and bool(self._device_data.get("last_data"))