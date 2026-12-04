"""Persistent storage."""

from homeassistant.helpers.storage import Store

from .const import (
    STORAGE_KEY,
    STORAGE_VERSION,
)


class LocalMatterBridgeStorage:
    """Store selected devices."""

    def __init__(self, hass):

        self._store = Store(
            hass,
            STORAGE_VERSION,
            STORAGE_KEY,
        )

    async def async_load(self):

        data = await self._store.async_load()

        if data is None:

            return {
                "selected_devices": []
            }

        return data

    async def async_save(
        self,
        data,
    ):

        await self._store.async_save(
            data
        )

    async def async_add_device(
        self,
        device,
    ):

        data = await self.async_load()

        found = False

        for existing in data[
            "selected_devices"
        ]:

            if (
                existing["device_id"]
                == device["device_id"]
            ):
                found = True

        if not found:

            data[
                "selected_devices"
            ].append(
                device
            )

        await self.async_save(
            data
        )

    async def async_get_selected(
        self,
    ):

        data = await self.async_load()

        return data[
            "selected_devices"
        ]