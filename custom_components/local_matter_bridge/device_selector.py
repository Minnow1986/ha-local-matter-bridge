"""Device selection."""

from .device_classifier import (
    classify_device,
)
from .device_discovery import (
    discover_devices,
)


async def select_device(
    hass,
    storage,
    device_name,
):
    """Select a device."""

    devices = discover_devices(
        hass
    )

    for device in devices:

        if (
            device["name"]
            == device_name
        ):

            await storage.async_add_device(
                {
                    "device_id": device["id"],
                    "device_name": device["name"],
                    "classification": (
                        classify_device(
                            device
                        ).value
                    ),
                }
            )

            return True

    return False

