"""Local Matter Bridge."""

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, ServiceCall

from .const import DOMAIN
from .discovery import discover_entities

_LOGGER = logging.getLogger(__name__)


async def async_setup(
    hass: HomeAssistant,
    config: dict,
) -> bool:
    """Set up integration."""

    hass.data.setdefault(DOMAIN, {})

    async def handle_discover(
        call: ServiceCall,
    ) -> None:
        """Discover supported entities."""

        entities = discover_entities(hass)

        _LOGGER.warning(
            "==== Local Matter Bridge Discovery ===="
        )

        for entity in entities:
            _LOGGER.warning(
                "%s -> %s",
                entity["entity_id"],
                entity["matter_type"],
            )

        _LOGGER.warning(
            "Discovered %s supported entities",
            len(entities),
        )

    hass.services.async_register(
        DOMAIN,
        "discover",
        handle_discover,
    )

    return True


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
) -> bool:

    hass.data[DOMAIN][entry.entry_id] = dict(
        entry.data
    )

    return True


async def async_unload_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
) -> bool:

    hass.data[DOMAIN].pop(
        entry.entry_id
    )

    return True
