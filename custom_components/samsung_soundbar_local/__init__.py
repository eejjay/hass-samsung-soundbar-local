"""Main integration file for Samsung Soundbar Local."""

from __future__ import annotations

import logging
import time
from datetime import timedelta
from typing import Any

from aiohttp import ClientSession
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST
from homeassistant.core import HomeAssistant
from homeassistant.helpers import aiohttp_client
from homeassistant.helpers.update_coordinator import (
    DataUpdateCoordinator,
    UpdateFailed,
)

from .const import (
    CONF_VERIFY_SSL,
    CONF_VOLUME_POLL_INTERVAL,
    DEFAULT_VOLUME_POLL_INTERVAL,
    DOMAIN,
    FAST_REFRESH_INTERVAL,
    FULL_REFRESH_INTERVAL,
    MAX_VOLUME_POLL_INTERVAL,
    MIN_VOLUME_POLL_INTERVAL,
    PLATFORMS,
)
from .soundbar import AsyncSoundbar, SoundbarApiError

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up a Samsung Soundbar from a config entry."""
    hass.data.setdefault(DOMAIN, {})

    session: ClientSession = aiohttp_client.async_create_clientsession(
        hass, verify_ssl=entry.data.get(CONF_VERIFY_SSL, False)
    )
    soundbar = AsyncSoundbar(
        host=entry.data[CONF_HOST],
        session=session,
        verify_ssl=entry.data.get(CONF_VERIFY_SSL, False),
    )

    poll_interval = min(
        max(
            float(entry.options.get(CONF_VOLUME_POLL_INTERVAL, DEFAULT_VOLUME_POLL_INTERVAL)),
            MIN_VOLUME_POLL_INTERVAL,
        ),
        MAX_VOLUME_POLL_INTERVAL,
    )
    last_full = 0.0
    last_fast = 0.0

    async def _async_update_data() -> dict[str, Any]:
        """Poll in three tiers so the cheap, important value is read most often.

        - every poll_interval: volume only (1 request)
        - every FAST_REFRESH_INTERVAL: power, volume and mute (3 requests)
        - every FULL_REFRESH_INTERVAL: everything (7 requests)
        """
        nonlocal last_full, last_fast
        now = time.monotonic()
        previous = coordinator.data if coordinator.data else None
        try:
            if previous is None or now - last_full >= FULL_REFRESH_INTERVAL:
                data = await soundbar.status()
                last_full = last_fast = now
                return data
            if now - last_fast >= FAST_REFRESH_INTERVAL:
                data = {**previous, **await soundbar.status_fast()}
                last_fast = now
                return data
            try:
                volume = await soundbar.volume()
            except (KeyError, TypeError, ValueError):
                return previous
            return {**previous, "volume": volume}
        except SoundbarApiError as err:
            raise UpdateFailed(err) from err

    coordinator = DataUpdateCoordinator(
        hass,
        _LOGGER,
        name=f"soundbar_{entry.data[CONF_HOST]}",
        update_method=_async_update_data,
        update_interval=timedelta(seconds=poll_interval),
    )

    await coordinator.async_config_entry_first_refresh()

    hass.data[DOMAIN][entry.entry_id] = {
        "coordinator": coordinator,
        "soundbar": soundbar,
    }

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_async_options_updated))
    return True


async def _async_options_updated(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Reload the entry when the options change, so the new interval takes effect."""
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id)
    return unload_ok
