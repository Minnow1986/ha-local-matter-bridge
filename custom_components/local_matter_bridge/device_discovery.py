"""Device discovery."""

from homeassistant.helpers import (
    device_registry as dr,
    entity_registry as er,
)


def discover_devices(hass):
    """Discover devices and associated entities."""

    devices = []

    device_registry = dr.async_get(hass)
    entity_registry = er.async_get(hass)

    for device in device_registry.devices:

        device_data = {
            "id": device.id,
            "name": (
                device.name_by_user
                or device.name
                or "Unknown Device"
            ),
            "manufacturer": device.manufacturer,
            "model": device.model,
            "entry_type": (
                str(device.entry_type)
                if device.entry_type
                else None
            ),
            "hw_version": device.hw_version,
            "sw_version": device.sw_version,
            "labels": list(device.labels),
            "entities": [],
        }

        entities = er.async_entries_for_device(
            entity_registry,
            device.id,
        )

        for entity in entities:
            #
            # 1. Skip disabled entities
            #
            if entity.disabled_by is not None:
                continue

            #
            # 2. Skip hidden entities
            #
            if entity.hidden_by is not None:
                continue

            state = hass.states.get(
                entity.entity_id
            )

            #
            # 3. Skip entities without state or unavailable/unknown
            #
            if state is None or state.state in (
                "unavailable",
                "unknown",
            ):
                continue

            device_data["entities"].append(
                {
                    "entity_id": entity.entity_id,
                    "domain": entity.entity_id.split(
                        "."
                    )[0],
                    "entity_category": (
                        str(entity.entity_category)
                        if entity.entity_category
                        else None
                    ),
                    "original_name": (
                        entity.original_name
                    ),
                }
            )

        #
        # Ignore devices without valid active entities
        #
        if not device_data["entities"]:
            continue

        devices.append(
            device_data
        )

    return devices


def get_filtered_entities(hass, selected_device_ids, selected_label_ids):
    """Get all valid active entities matching selected devices or labels."""
    all_devices = discover_devices(hass)
    
    target_device_ids = set(selected_device_ids)
    selected_labels_set = set(selected_label_ids)
    
    # Expand labels to device IDs
    for dev in all_devices:
        if any(label in selected_labels_set for label in dev.get("labels", [])):
            target_device_ids.add(dev["id"])
            
    filtered_entities = []
    for dev in all_devices:
        if dev["id"] in target_device_ids:
            filtered_entities.extend(dev["entities"])
            
    return filtered_entities