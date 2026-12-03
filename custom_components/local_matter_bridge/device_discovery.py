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

    for device in device_registry.devices.values():

        device_data = {
            "id": device.id,
            "name": device.name_by_user
            or device.name
            or "Unknown Device",
            "manufacturer": device.manufacturer,
            "model": device.model,
            "entities": [],
        }

        for entity in er.async_entries_for_device(
            entity_registry,
            device.id,
        ):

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
                }
            )

        #
        # Ignore devices without entities
        #
        if not device_data["entities"]:
            continue

        devices.append(device_data)

    return devices
