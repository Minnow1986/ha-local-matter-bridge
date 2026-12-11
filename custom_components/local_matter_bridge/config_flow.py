"""Config flow for Local Matter Bridge."""

from __future__ import annotations

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.helpers import selector

from .const import (
    CONF_SELECTED_DEVICES,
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

            await self.async_set_unique_id(
                DOMAIN
            )

            self._abort_if_unique_id_configured()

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

        self._config_entry = (
            config_entry
        )

    async def async_step_init(
        self,
        user_input=None,
    ):
        """Manage options."""

        devices = discover_devices(
            self.hass
        )

        device_options = {}

        for device in sorted(
            devices,
            key=lambda x: x["name"],
        ):

            device_options[
                device["id"]
            ] = (
                f'{device["name"]}'
            )

        current_selection = (
            self._config_entry.options.get(
                CONF_SELECTED_DEVICES,
                [],
            )
        )

        if user_input is not None:

            return self.async_create_entry(
                title="",
                data=user_input,
            )

        schema = vol.Schema(
            {
                vol.Optional(
                    CONF_SELECTED_DEVICES,
                    default=current_selection,
                ): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=[
                            selector.SelectOptionDict(
                                value=device_id,
                                label=name,
                            )
                            for (
                                device_id,
                                name,
                            ) in device_options.items()
                        ],
                        multiple=True,
                        mode=selector.SelectSelectorMode.DROPDOWN,
                    )
                )
            }
        )

        return self.async_show_form(
            step_id="init",
            data_schema=schema,
        )
