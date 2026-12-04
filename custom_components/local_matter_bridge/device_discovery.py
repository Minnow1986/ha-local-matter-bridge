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

    #
    # Home Assistant deprecated:
    # device_registry.devices.values()
    #
    # Iterate devices directly instead.
    #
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
            "entities": [],
        }

        entities = er.async_entries_for_device(
            entity_registry,
            device.id,
        )

        for entity in entities:

            state = hass.states.get(
                entity.entity_id
            )

            #
            # Skip entities without state
            #
            if state is None:
                continue

            #
            # Skip unavailable entities
            #
            if state.state in (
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
                    "disabled_by": (
                        str(entity.disabled_by)
                        if entity.disabled_by
                        else None
                    ),
                }
            )

        #
        # Ignore devices without entities
        #
        if not device_data["entities"]:
            continue

        devices.append(
            device_data
        )

    return devices