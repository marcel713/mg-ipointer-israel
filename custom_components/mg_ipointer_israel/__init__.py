"""MG iPointer Israel integration."""
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import IpApi
from .const import CONF_PHONE, CONF_VEHICLE_NUMBER, DOMAIN
from .coordinator import IpCoordinator

PLATFORMS = ["sensor", "device_tracker"]


async def async_setup_entry(hass, entry):
    api = IpApi(
        async_get_clientsession(hass),
        entry.data[CONF_PHONE],
        entry.data[CONF_VEHICLE_NUMBER],
    )
    coordinator = IpCoordinator(hass, entry, api)
    try:
        await coordinator.async_config_entry_first_refresh()
    except Exception as err:
        raise ConfigEntryNotReady("Unable to connect to iPointer") from err
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator
    entry.async_on_unload(entry.add_update_listener(async_reload_entry))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_reload_entry(hass, entry):
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass, entry):
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id)
    return unload_ok
