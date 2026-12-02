"""Local Matter Bridge."""

import logging
from collections import Counter

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, ServiceCall

from .const import DOMAIN
from .discovery import discover_entities
from .logger_manager import (
    get_level,
    set_level,
)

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

        discovery = discover_entities(hass)

        entities = discovery["entities"]

        counts = Counter(
            entity["matter_type"]
            for entity in entities
        )

        report = [
            "",
            "==== Local Matter Bridge Discovery ====",
            f"Discovered: {discovery['count']}",
            f"Skipped unavailable: {discovery['skipped_unavailable']}",
            f"Skipped unknown: {discovery['skipped_unknown']}",
            f"Skipped unsupported: {discovery['skipped_unsupported']}",
            "",
            "Matter Type Summary:",
        ]

        for matter_type in sorted(counts):
            report.append(
                f"  {matter_type}: {counts[matter_type]}"
            )

        report.append(
            "======================================="
        )

        _LOGGER.warning(
            "\n".join(report)
        )

    async def handle_set_log_level(
        call: ServiceCall,
    ) -> None:
        """Set runtime logging level."""

        level = call.data.get(
            "level",
            "INFO",
        )

        set_level(level)

        _LOGGER.warning(
            "Logger level changed to %s",
            level,
        )

    async def handle_show_status(
        call: ServiceCall,
    ) -> None:
        """Show runtime status."""

        discovery = discover_entities(hass)

        report = [
            "",
            "==== Local Matter Bridge Status ====",
            f"Current Log Level: {get_level()}",
            f"Discovered Entities: {discovery['count']}",
            f"Skipped Unavailable: {discovery['skipped_unavailable']}",
            f"Skipped Unknown: {discovery['skipped_unknown']}",
            "Configured Entities: 0",
            "Matter Bridge Status: Not Started",
            "=================================",
        ]

        _LOGGER.warning(
            "\n".join(report)
        )

    hass.services.async_register(
        DOMAIN,
        "discover",
        handle_discover,
    )

    hass.services.async_register(
        DOMAIN,
        "set_log_level",
        handle_set_log_level,
    )

    hass.services.async_register(
        DOMAIN,
        "show_status",
        handle_show_status,
    )

    return True


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
) -> bool:
    """Set up config entry."""

    hass.data[DOMAIN][entry.entry_id] = dict(
        entry.data
    )

    return True


async def async_unload_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
) -> bool:
    """Unload config entry."""

    hass.data[DOMAIN].pop(
        entry.entry_id,
        None,
    )

    return True