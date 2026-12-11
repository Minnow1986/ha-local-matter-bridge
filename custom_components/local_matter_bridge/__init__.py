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

        for entry_id in hass.data[DOMAIN]:

            entry = hass.config_entries.async_get_entry(
                entry_id
            )

            if not entry:
                continue

            selected_dev = (
                entry.options.get(
                    CONF_SELECTED_DEVICES,
                    [],
                )
            )
            selected_lab = (
                entry.options.get(
                    CONF_SELECTED_LABELS,
                    [],
                )
            )
            
            entities = get_filtered_entities(hass, selected_dev, selected_lab)

            report.append("")
            report.append(
                f"Config Entry: {entry.title}"
            )
            report.append(
                f"Selected Devices: {len(selected_dev)}"
            )
            report.append(
                f"Selected Labels: {len(selected_lab)}"
            )
            report.append(
                f"Total Active Entities Exposed: {len(entities)}"
            )

        report.append("")
        report.append(
            "=================================="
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

        total_entities = 0

        for entry_id in hass.data[DOMAIN]:

            entry = hass.config_entries.async_get_entry(
                entry_id
            )

            if not entry:
                continue

            selected_dev = entry.options.get(CONF_SELECTED_DEVICES, [])
            selected_lab = entry.options.get(CONF_SELECTED_LABELS, [])
            
            ents = get_filtered_entities(hass, selected_dev, selected_lab)
            total_entities += len(ents)

        report = [
            "",
            "==== Local Matter Bridge Status ====",
            f"Current Log Level: {get_level()}",
            f"Total Exposed Active Entities: {total_entities}",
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
    ] = entry

    selected_dev = entry.options.get(CONF_SELECTED_DEVICES, [])
    selected_lab = entry.options.get(CONF_SELECTED_LABELS, [])
    
    active_entities = get_filtered_entities(hass, selected_dev, selected_lab)
    
    device_registry = dr.async_get(hass)
    entity_registry = er.async_get(hass)
    
    for ent_info in active_entities:
        entity_entry = entity_registry.async_get(ent_info["entity_id"])
        if entity_entry and entity_entry.device_id:
            device_registry.async_update_device(
                entity_entry.device_id,
                add_config_entry_id=entry.entry_id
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
