"""Local Matter Bridge."""

import logging
from collections import Counter

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import (
    HomeAssistant,
    ServiceCall,
)
from homeassistant.helpers import (
    device_registry as dr,
    entity_registry as er,
)

from .const import (
    CONF_SELECTED_DEVICES,
    CONF_SELECTED_LABELS,
    DOMAIN,
)
from .device_classifier import (
    classify_device,
)
from .device_discovery import (
    discover_devices,
    get_filtered_entities,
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
from .matter_bridge import LocalMatterHub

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

    async def handle_show_selected(
        call: ServiceCall,
    ) -> None:

        report = [
            "",
            "==== Selected Devices & Labels ====",
        ]

        for entry_id, hub in hass.data[DOMAIN].items():
            entry = hub.entry
            selected_dev = entry.options.get(CONF_SELECTED_DEVICES, [])
            selected_lab = entry.options.get(CONF_SELECTED_LABELS, [])
            exposed = entry.options.get("exposed_entities", [])

            report.append("")
            report.append(f"Config Entry: {entry.title}")
            report.append(f"Selected Devices: {len(selected_dev)}")
            report.append(f"Selected Labels: {len(selected_lab)}")
            report.append(f"Exposed Entities: {len(exposed)}")
            report.append(f"Pairing Code: {hub.passcode}")

        report.append("")
        report.append("==================================")
        _LOGGER.warning("\n".join(report))

    async def handle_show_qr(
        call: ServiceCall,
    ) -> None:
        """Service to view QR code for a bridge."""
        entry_id = call.data.get("entry_id")
        if entry_id and entry_id in hass.data[DOMAIN]:
            hub = hass.data[DOMAIN][entry_id]
            _LOGGER.warning(
                f"\n--- QR CODE FOR {hub.entry.title} ---\n"
                f"Manual Passcode: {hub.passcode}\n"
                f"QR String: {hub.qr_code_str}\n"
                "--------------------------------"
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

        total_entities = 0

        for entry_id, hub in hass.data[DOMAIN].items():
            exposed = hub.entry.options.get("exposed_entities", [])
            total_entities += len(exposed)

        report = [
            "",
            "==== Local Matter Bridge Status ====",
            f"Current Log Level: {get_level()}",
            f"Total Exposed Active Entities: {total_entities}",
            f"Active Bridges: {len(hass.data[DOMAIN])}",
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
        "show_selected",
        handle_show_selected,
    )

    hass.services.async_register(
        DOMAIN,
        "show_qr_code",
        handle_show_qr,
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

    hub = LocalMatterHub(hass, entry)
    await hub.start()
    
    hass.data[DOMAIN][
        entry.entry_id
    ] = hub

    return True


async def async_unload_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
) -> bool:

    if entry.entry_id in hass.data[DOMAIN]:
        hub = hass.data[DOMAIN][entry.entry_id]
        await hub.stop()
        hass.data[DOMAIN].pop(
            entry.entry_id,
            None,
        )

    return True
