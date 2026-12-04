"""Config flow for Local Matter Bridge."""

from __future__ import annotations

import voluptuous as vol

from homeassistant import config_entries

from .const import DOMAIN, DEFAULT_NAME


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
        """Handle initial setup."""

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
        """Get the options flow."""

        return (
            LocalMatterBridgeOptionsFlow(
                config_entry
            )
        )


class LocalMatterBridgeOptionsFlow(
    config_entries.OptionsFlow,
):
    """Handle options."""

    def __init__(
        self,
        config_entry,
    ):
        self.config_entry = (
            config_entry
        )

    async def async_step_init(
        self,
        user_input=None,
    ):
        """Manage options."""

        if user_input is not None:

            return (
                self.async_create_entry(
                    title="",
                    data=user_input,
                )
            )

        current_name = (
            self.config_entry.data.get(
                "name",
                DEFAULT_NAME,
            )
        )

        schema = vol.Schema(
            {
                vol.Required(
                    "name",
                    default=current_name,
                ): str,
            }
        )

        return self.async_show_form(
            step_id="init",
            data_schema=schema,
        )