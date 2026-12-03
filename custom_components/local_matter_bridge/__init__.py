"""Local Matter Bridge."""

import logging
from collections import Counter

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, ServiceCall

from .const import DOMAIN
from .device_classifier import classify_device
from .device_discovery import discover_devices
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

    async def handle_discover_devices(
        call: ServiceCall,
    ) -> None:
        """Discover devices."""

        devices = discover_devices(hass)

        report = [
            "",
            "==== Device Discovery ====",
            f"Devices Discovered: {len(devices)}",
            "==========================",
        ]

        _LOGGER.warning(
            "\n".join(report)
        )

    async def handle_discover_candidates(
        call: ServiceCall,
    ) -> None:
        """Classify devices."""

        devices = discover_devices(hass)

        counts = Counter()

        samples = {
            "control": [],
            "sensor": [],
            "hybrid": [],
            "infrastructure": [],
        }

        for device in devices:

            classification = classify_device(
                device
            )

            counts[
                classification.value
            ] += 1

            if (
                len(
                    samples[
                        classification.value
                    ]
                )
                < 10
            ):
                samples[
                    classification.value
                ].append(
                    device["name"]
                )

        report = [
            "",
            "==== Device Classification ====",
            f"Devices Discovered: {len(devices)}",
            "",
            "Classification Counts:",
            f"  Control: {counts['control']}",
            f"  Sensor: {counts['sensor']}",
            f"  Hybrid: {counts['hybrid']}",
            f"  Infrastructure: {counts['infrastructure']}",
            "",
            "Hybrid Examples:",
        ]

        report.extend(
            [
                f"  {name}"
                for name in samples["hybrid"]
            ]
        )

        report.append("")
        report.append(
            "Control Examples:"
        )

        report.extend(
            [
                f"  {name}"
                for name in samples["control"]
            ]
        )

        report.append("")
        report.append(
            "Sensor Examples:"
        )

        report.extend(
            [
                f"  {name}"
                for name in samples["sensor"]
            ]
        )

        report.append("")
        report.append(
            "================================"
        )

        _LOGGER.warning(
            "\n".join(report)
        )

    async def handle_set_log_level(
        call: ServiceCall,
    ) -> None:
        """Set runtime log level."""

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
        """Show status."""

        devices = discover_devices(hass)

        report = [
            "",
            "==== Local Matter Bridge Status ====",
            f"Current Log Level: {get_level()}",
            f"Discovered Devices: {len(devices)}",
            "Configured Devices: 0",
            "Matter Bridge Status: Not Started",
            "===================================",
        ]

        _LOGGER.warning(
            "\n".join(report)
        )

    hass.services.async_register(
        DOMAIN,
        "discover_devices",
        handle_discover_devices,
    )

    hass.services.async_register(
        DOMAIN,
        "discover_candidates",
        handle_discover_candidates,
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
