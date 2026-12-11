"""Config flow for Local Matter Bridge."""

from __future__ import annotations

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.helpers import selector
from homeassistant.helpers import label_registry as lr

from .const import (
    CONF_SELECTED_DEVICES,
    CONF_SELECTED_LABELS,
    DEFAULT_NAME,
    DOMAIN,
)
from .device_discovery import discover_devices, get_filtered_entities


class LocalMatterBridgeConfigFlow(
    config_entries.ConfigFlow,
    domain=DOMAIN,
):
    """Handle Local Matter Bridge config flow."""

    VERSION = 1

    async def async_step_user(
        self,
        user_input=None,
    ):
        """Handle setup."""
        if user_input is not None:
            return self.async_create_entry(
                title=user_input["name"],
                data=user_input,
            )

        schema = vol.Schema(
            {
                vol.Required(
                    "name",
                    default=DEFAULT_NAME,
                ): str,
            }
        )

        return self.async_show_form(
            step_id="user",
            data_schema=schema,
        )

    @staticmethod
    def async_get_options_flow(
        config_entry,
    ):
        """Return options flow."""
        return LocalMatterBridgeOptionsFlow(config_entry)


class LocalMatterBridgeOptionsFlow(
    config_entries.OptionsFlow,
):
    """Manage Local Matter Bridge options."""

    def __init__(
        self,
        config_entry,
    ):
        self._config_entry = config_entry
        self._selected_labels = []
        self._selected_devices = []

    async def async_step_init(
        self,
        user_input=None,
    ):
        """Step 1: Select Labels and Devices."""
        if user_input is not None:
            self._selected_labels = user_input.get(CONF_SELECTED_LABELS, [])
            self._selected_devices = user_input.get(CONF_SELECTED_DEVICES, [])
            # Move to step 2 to see and refine the specific entities
            return await self.async_step_entities()

        # Discover devices
        devices = discover_devices(self.hass)
        device_options = {dev["id"]: dev["name"] for dev in sorted(devices, key=lambda x: x["name"])}

        # Discover labels
        label_registry = lr.async_get(self.hass)
        label_options = {label.label_id: label.name for label in label_registry.labels.values()}

        current_devices = self._config_entry.options.get(CONF_SELECTED_DEVICES, [])
        current_labels = self._config_entry.options.get(CONF_SELECTED_LABELS, [])

        schema = vol.Schema(
            {
                vol.Optional(
                    CONF_SELECTED_LABELS,
                    default=current_labels,
                ): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=[
                            selector.SelectOptionDict(value=label_id, label=name)
                            for label_id, name in label_options.items()
                        ],
                        multiple=True,
                        mode=selector.SelectSelectorMode.DROPDOWN,
                    )
                ),
                vol.Optional(
                    CONF_SELECTED_DEVICES,
                    default=current_devices,
                ): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=[
                            selector.SelectOptionDict(value=device_id, label=name)
                            for device_id, name in device_options.items()
                        ],
                        multiple=True,
                        mode=selector.SelectSelectorMode.DROPDOWN,
                    )
                ),
            }
        )

        return self.async_show_form(
            step_id="init",
            data_schema=schema,
            description_placeholders={"step": "Select labels or devices to filter by."},
        )

    async def async_step_entities(
        self,
        user_input=None,
    ):
        """Step 2: See and select the exact active entities."""
        # Resolve all active entities matching the labels/devices from Step 1
        matched_entities = get_filtered_entities(self.hass, self._selected_devices, self._selected_labels)
        
        entity_options = {
            ent["entity_id"]: f"{ent.get('original_name') or ent['entity_id']} ({ent['entity_id']})"
            for ent in matched_entities
        }

        if user_input is not None:
            # Save everything into options
            return self.async_create_entry(
                title="",
                data={
                    CONF_SELECTED_LABELS: self._selected_labels,
                    CONF_SELECTED_DEVICES: self._selected_devices,
                    "exposed_entities": user_input.get("exposed_entities", []),
                },
            )

        # Default all matched active entities to checked
        current_exposed = self._config_entry.options.get(
            "exposed_entities",
            list(entity_options.keys()),
        )
        # Ensure we only default to ones that actually exist in our current match
        valid_defaults = [e for e in current_exposed if e in entity_options]

        schema = vol.Schema(
            {
                vol.Optional(
                    "exposed_entities",
                    default=valid_defaults,
                ): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=[
                            selector.SelectOptionDict(value=ent_id, label=name)
                            for ent_id, name in entity_options.items()
                        ],
                        multiple=True,
                        mode=selector.SelectSelectorMode.LIST,  # Shows a nice checklist!
                    )
                )
            }
        )

        return self.async_show_form(
            step_id="entities",
            data_schema=schema,
            description_placeholders={
                "info": f"Found {len(entity_options)} active entities matching your labels/devices. Select which ones to expose:"
            },
        )