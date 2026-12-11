"""Config flow for Local Matter Bridge."""

from __future__ import annotations

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.helpers import selector
from homeassistant.helpers import label_registry as lr

from .const import (
    CONF_SELECTED_DEVICES,
    DEFAULT_NAME,
    DOMAIN,
)
from .device_discovery import discover_devices

CONF_SELECTED_LABELS = "selected_labels"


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
            # Allow multiple instances by NOT setting a static unique ID or aborting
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

        return (
            LocalMatterBridgeOptionsFlow(
                config_entry
            )
        )


class LocalMatterBridgeOptionsFlow(
    config_entries.OptionsFlow,
):
    """Manage Local Matter Bridge options."""

    def __init__(
        self,
        config_entry,
    ):
        self._config_entry = config_entry

    async def async_step_init(
        self,
        user_input=None,
    ):
        """Manage options."""
        if user_input is not None:
            return self.async_create_entry(
                title="",
                data=user_input,
            )

        # Discover devices
        devices = discover_devices(self.hass)
        device_options = {}
        for device in sorted(devices, key=lambda x: x["name"]):
            device_options[device["id"]] = device["name"]

        # Discover labels
        label_registry = lr.async_get(self.hass)
        label_options = {
            label.label_id: label.name
            for label in label_registry.labels.values()
        }

        current_devices = self._config_entry.options.get(
            CONF_SELECTED_DEVICES,
            [],
        )
        current_labels = self._config_entry.options.get(
            CONF_SELECTED_LABELS,
            [],
        )

        schema = vol.Schema(
            {
                vol.Optional(
                    CONF_SELECTED_DEVICES,
                    default=current_devices,
                ): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=[
                            selector.SelectOptionDict(
                                value=device_id,
                                label=name,
                            )
                            for device_id, name in device_options.items()
                        ],
                        multiple=True,
                        mode=selector.SelectSelectorMode.DROPDOWN,
                    )
                ),
                vol.Optional(
                    CONF_SELECTED_LABELS,
                    default=current_labels,
                ): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=[
                            selector.SelectOptionDict(
                                value=label_id,
                                label=name,
                            )
                            for label_id, name in label_options.items()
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