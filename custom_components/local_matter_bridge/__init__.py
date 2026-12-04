"""Local Matter Bridge."""

import logging
from collections import Counter

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import (
    HomeAssistant,
    ServiceCall,
)

from .const import DOMAIN
from .device_classifier import (
    classify_device,
)
from .device_discovery import (
    discover_devices,
)
from .device_selector import (
    select_device,
)
from .logger_manager import (
    get_level,
    set_level,
)
from .storage import (
    LocalMatterBridgeStorage,
)

_LOGGER = logging.getLogger(
    __name__
)


async def async_setup(
    hass: HomeAssistant,
    config: dict,
) -> bool:

    hass.data.setdefault(
        DOMAIN,
        {},
    )

    storage = (
        LocalMatterBridgeStorage(
            hass
        )
    )

    async def handle_discover_candidates(
        call: ServiceCall,
    ) -> None:

        devices = discover_devices(
            hass
        )

        counts = Counter()

        for device in devices:

            classification = (
                classify_device(
                    device
                )
            )

            counts[
                classification.value
            ] += 1

        report = [
            "",
            "==== Device Classification ====",
            f"Devices Discovered: {len(devices)}",
            "",
            f"Control: {counts['control']}",
            f"Sensor: {counts['sensor']}",
            f"Hybrid: {counts['hybrid']}",
            f"Infrastructure: {counts['infrastructure']}",
            "",
            "================================",
        ]

        _LOGGER.warning(
            "\n".join(
                report
            )
        )

    async def handle_select_device(
        call: ServiceCall,
    ) -> None:

        device_name = (
            call.data.get(
                "device_name"
            )
        )

        success = (
            await select_device(
                hass,
                storage,
                device_name,
            )
        )

        if success:

            _LOGGER.warning(
                'Selected "%s"',
                device_name,
            )

        else:

            _LOGGER.warning(
                'Device "%s" not found',
                device_name,
            )

    async def handle_show_selected(
        call: ServiceCall,
    ) -> None:

        selected = (
            await storage.async_get_selected()
        )

        report = [
            "",
            "==== Selected Devices ====",
            "",
        ]

        for device in selected:

            report.append(
                f'{device["device_name"]} '
                f'({device["classification"]})'
            )

        report.append("")
        report.append(
            "=========================="
        )

        _LOGGER.warning(
            "\n".join(
                report
            )
        )

    async def handle_set_log_level(
        call: ServiceCall,
    ) -> None:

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

        selected = (
            await storage.async_get_selected()
        )

        report = [
            "",
            "==== Local Matter Bridge Status ====",
            f"Current Log Level: {get_level()}",
            f"Selected Devices: {len(selected)}",
            "Matter Bridge Status: Not Started",
            "===================================",
        ]

        _LOGGER.warning(
            "\n".join(
                report
            )
        )

    hass.services.async_register(
        DOMAIN,
        "discover_candidates",
        handle_discover_candidates,
    )

    hass.services.async_register(
        DOMAIN,
        "select_device",
        handle_select_device,
    )

    hass.services.async_register(
        DOMAIN,
        "show_selected",
        handle_show_selected,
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

    hass.data[DOMAIN][
        entry.entry_id
    ] = dict(
        entry.data
    )

    return True


async def async_unload_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
) -> bool:

    hass.data[DOMAIN].pop(
        entry.entry_id,
        None,
    )

    return True
