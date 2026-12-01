from homeassistant.helpers.storage import Store

from .const import (
    STORAGE_KEY,
    STORAGE_VERSION,
)


class LocalMatterBridgeStorage:
    """Store exposed entities."""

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
                "entities": []
            }

        return data

    async def async_add_entity(
        self,
        entity_id,
    ):
        data = await self.async_load()

        if entity_id not in data["entities"]:
            data["entities"].append(entity_id)

        await self._store.async_save(data)

    async def async_remove_entity(
        self,
        entity_id,
    ):
        data = await self.async_load()

        if entity_id in data["entities"]:
            data["entities"].remove(entity_id)

        await self._store.async_save(data)
