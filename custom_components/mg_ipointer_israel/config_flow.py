"""Config flow for MG iPointer Israel."""
from __future__ import annotations

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import IpApi, IpAuthError, IpNothingError
from .const import (
    CONF_ACCESS_TOKEN, CONF_PHONE, CONF_REFRESH_TOKEN, CONF_VEHICLE_NUMBER, DOMAIN,
)


class IpConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    def __init__(self) -> None:
        self.phone = ""
        self.vehicle_number = ""
        self.api: IpApi | None = None

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            self.phone = user_input[CONF_PHONE]
            self.vehicle_number = user_input[CONF_VEHICLE_NUMBER]
            self.api = IpApi(
                async_get_clientsession(self.hass), self.phone, self.vehicle_number
            )
            try:
                await self.api.request_otp()
                return await self.async_step_otp()
            except IpNothingError:
                errors["base"] = "cannot_connect"
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({
                vol.Required(CONF_PHONE): str,
                vol.Required(CONF_VEHICLE_NUMBER): str,
            }),
            errors=errors,
        )

    async def async_step_otp(self, user_input=None):
        errors = {}
        if user_input is not None and self.api:
            try:
                data = await self.api.verify_otp(user_input["code"])
                await self.async_set_unique_id(self.api.vehicle_number)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=f"MG iPointer ({self.api.vehicle_number})",
                    data={
                        CONF_PHONE: self.phone,
                        CONF_VEHICLE_NUMBER: self.vehicle_number,
                        CONF_ACCESS_TOKEN: self.api.access_token,
                        CONF_REFRESH_TOKEN: self.api.refresh_token,
                    },
                )
            except IpAuthError:
                errors["base"] = "invalid_auth"
            except IpNothingError:
                errors["base"] = "cannot_connect"
        return self.async_show_form(
            step_id="otp",
            data_schema=vol.Schema({vol.Required("code"): str}),
            errors=errors,
            description_placeholders={"phone": self.phone},
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return IpOptionsFlow()


class IpOptionsFlow(config_entries.OptionsFlow):
    """Options flow placeholder for future settings."""
    async def async_step_init(self, user_input=None):
        return self.async_abort(reason="no_options")
