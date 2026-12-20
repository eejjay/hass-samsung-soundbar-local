"""Config flow for Samsung Soundbar Local."""

from __future__ import annotations

from aiohttp import ClientError
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.const import CONF_HOST
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers import aiohttp_client

from .const import (
    CONF_VERIFY_SSL,
    CONF_VOLUME_POLL_INTERVAL,
    DEFAULT_VOLUME_POLL_INTERVAL,
    DOMAIN,
    MAX_VOLUME_POLL_INTERVAL,
    MIN_VOLUME_POLL_INTERVAL,
)
from .soundbar import AsyncSoundbar, SoundbarApiError


class SoundbarLocalConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for the Soundbar."""

    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        """Return the options flow."""
        return SoundbarOptionsFlow()

    async def async_step_user(self, user_input: dict | None = None) -> FlowResult:
        """Handle the step when user initiates a flow via the UI."""
        errors = {}
        if user_input is not None:
            verify_ssl = user_input.get(CONF_VERIFY_SSL, False)
            session = aiohttp_client.async_get_clientsession(self.hass, verify_ssl=verify_ssl)
            soundbar = AsyncSoundbar(
                host=user_input[CONF_HOST], session=session, verify_ssl=verify_ssl
            )
            try:
                await soundbar.create_token()
                await soundbar.power_state()
            except (SoundbarApiError, ClientError, KeyError, TypeError, ValueError):
                errors["base"] = "cannot_connect"
            else:
                await self.async_set_unique_id(user_input[CONF_HOST])
                self._abort_if_unique_id_configured()
                return self.async_create_entry(title=user_input[CONF_HOST], data=user_input)

        return self.async_show_form(
            step_id="user",
            errors=errors,
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_HOST): str,
                    vol.Optional(CONF_VERIFY_SSL, default=False): bool,
                }
            ),
        )


class SoundbarOptionsFlow(config_entries.OptionsFlow):
    """Options: how often the volume is polled."""

    async def async_step_init(self, user_input: dict | None = None) -> FlowResult:
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        current = self.config_entry.options.get(
            CONF_VOLUME_POLL_INTERVAL, DEFAULT_VOLUME_POLL_INTERVAL
        )
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_VOLUME_POLL_INTERVAL, default=current): vol.All(
                        vol.Coerce(float),
                        vol.Range(min=MIN_VOLUME_POLL_INTERVAL, max=MAX_VOLUME_POLL_INTERVAL),
                    )
                }
            ),
        )
