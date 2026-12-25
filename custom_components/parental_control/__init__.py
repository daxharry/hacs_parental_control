"""Parental Control integration for Home Assistant."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .const import CONF_SWITCH_ENTITIES, CONF_SWITCH_ENTITY, DOMAIN, normalize_switch_entities
from .controller import ParentalControlController

PLATFORMS = [Platform.SWITCH, Platform.BINARY_SENSOR, Platform.SENSOR]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Parental Control from a config entry."""
    controller = ParentalControlController(hass, entry)
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = controller
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    await controller.async_start()
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    controller: ParentalControlController = hass.data[DOMAIN][entry.entry_id]
    await controller.async_stop()
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id)
    return unload_ok


async def _async_update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Reload the integration when options change."""
    await hass.config_entries.async_reload(entry.entry_id)


async def async_migrate_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Migrate a config entry to the current version."""
    if entry.version < 2:
        data = dict(entry.data)
        data[CONF_SWITCH_ENTITIES] = normalize_switch_entities(data)
        data.pop(CONF_SWITCH_ENTITY, None)
        hass.config_entries.async_update_entry(entry, data=data)
        entry.version = 2
    if entry.version < 3:
        # v3 reads a Schedule helper. Legacy weekday keys stay until the
        # user picks a schedule entity in the options flow.
        entry.version = 3
    return True
