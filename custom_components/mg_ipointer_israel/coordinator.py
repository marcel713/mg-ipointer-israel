"""Data coordinator."""
from __future__ import annotations

import logging

from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import IpApi, IpAuthError, IpNothingError
from .const import CONF_ACCESS_TOKEN, CONF_PHONE, CONF_REFRESH_TOKEN, CONF_VEHICLE_NUMBER, DOMAIN, UPDATE_INTERVAL

_LOGGER = logging.getLogger(__name__)


class IpCoordinator(DataUpdateCoordinator):
    def __init__(self, hass, entry, api: IpApi):
        super().__init__(
            hass, _LOGGER, name=DOMAIN, update_interval=UPDATE_INTERVAL
        )
        self.entry = entry
        self.api = api
        self.api.access_token = entry.data.get(CONF_ACCESS_TOKEN)
        self.api.refresh_token = entry.data.get(CONF_REFRESH_TOKEN)

    async def _async_update_data(self):
        try:
            try:
                vehicle = await self.api.get_vehicle_info()
            except IpAuthError:
                await self.api.refresh()
                vehicle = await self.api.get_vehicle_info()
            try:
                location = await self.api.get_location()
            except IpNothingError:
                location = {}
            return {"vehicle": vehicle, "location": location}
        except IpAuthError as err:
            raise UpdateFailed("iPointer authentication expired") from err
        except IpNothingError as err:
            raise UpdateFailed("Unable to retrieve iPointer vehicle data") from err
