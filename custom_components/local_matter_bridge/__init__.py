"""Local Matter Bridge."""

import logging
from collections import Counter

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, ServiceCall

from .const import DOMAIN
from .discovery import discover_entities

_LOGGER = logging.getLogger(__name__)


async def async_setup(
    hass: HomeAssistant,
    config: dict,
) -> bool:
    """Set up Local Matter Bridge."""

    hass.data.setdefault(DOMAIN, {})

    async def handle_discover(
        call: ServiceCall,
    ) -> None:
        """Discover supported entities."""

        entities = discover_entities(hass)

        counts = Counter(
            entity["matter_type"]
            for entity in entities
        )

        _LOGGER.warning(
            "==== Local Matter Bridge Discovery ===="
        )

        _LOGGER.warning(
            "Discovered %s supported entities",
            len(entities),
        )

        _LOGGER.warning(
            "Matter Type Summary:"
        )

        for matter_type in sorted(counts):
            _LOGGER.warning(
                "  %s: %s",
                matter_type,
                counts[matter_type],
            )

        _LOGGER.warning(
            "======================================="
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
    """Set up a config entry."""

    hass.data[DOMAIN][entry.entry_id] = dict(
        entry.data
    )

    return True


async def async_unload_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
) -> bool:
    """Unload a config entry."""

    hass.data[DOMAIN].pop(
        entry.entry_id,
        None,
    )

    return True