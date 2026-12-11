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
from .device_discovery import discover_devices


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
            return await self.async_step_devices()

        devices = discover_devices(self.hass)
        device_options = {dev["id"]: dev["name"] for dev in sorted(devices, key=lambda x: x["name"])}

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
        )

    async def async_step_devices(
        self,
        user_input=None,
    ):
        """Step 2: See and select clean Device Names."""
        all_devices = discover_devices(self.hass)
        
        target_device_ids = set(self._selected_devices)
        selected_labels_set = set(self._selected_labels)
        
        # Find devices matching labels
        matched_devs = []
        for dev in all_devices:
            if dev["id"] in target_device_ids or any(l in selected_labels_set for l in dev.get("labels", [])):
                # Check if device has at least one primary control entity (not config/diagnostic)
                primary_ents = [
                    e for e in dev["entities"] 
                    if e.get("entity_category") is None or e.get("entity_category") == "None"
                ]
                if primary_ents:
                    matched_devs.append(dev)

        device_options = {
            dev["id"]: f"{dev['name']} ({len([e for e in dev['entities'] if e.get('entity_category') is None or e.get('entity_category') == 'None'])} controls)"
            for dev in sorted(matched_devs, key=lambda x: x["name"])
        }

        if user_input is not None:
            final_selected_devices = user_input.get("final_devices", [])
            
            # Automatically resolve all primary control entities for the chosen devices
            exposed_entities = []
            for dev in matched_devs:
                if dev["id"] in final_selected_devices:
                    for ent in dev["entities"]:
                        if ent.get("entity_category") is None or ent.get("entity_category") == "None":
                            exposed_entities.append(ent["entity_id"])

            return self.async_create_entry(
                title="",
                data={
                    CONF_SELECTED_LABELS: self._selected_labels,
                    CONF_SELECTED_DEVICES: final_selected_devices,
                    "exposed_entities": exposed_entities,
                },
            )

        current_final = self._config_entry.options.get(
            CONF_SELECTED_DEVICES,
            list(device_options.keys()),
        )

        schema = vol.Schema(
            {
                vol.Optional(
                    "final_devices",
                    default=[d for d in current_final if d in device_options],
                ): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=[
                            selector.SelectOptionDict(value=dev_id, label=name)
                            for dev_id, name in device_options.items()
                        ],
                        multiple=True,
                        mode=selector.SelectSelectorMode.LIST,
                    )
                )
            }
        )

        return self.async_show_form(
            step_id="devices",
            data_schema=schema,
            description_placeholders={
                "info": f"Found {len(device_options)} devices. Select devices to expose their primary controls:"
            },
        )