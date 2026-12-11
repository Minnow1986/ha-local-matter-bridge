"""Config flow for Local Matter Bridge."""

from __future__ import annotations

import voluptuous as vol
import random
import datetime
import qrcode
import io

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


def generate_ascii_qr(text):
    """Generate a clean ASCII QR code viewable in HA markdown."""
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=1,
        border=1,
    )
    qr.add_data(text)
    qr.make(fit=True)
    
    # Build unicode block representation
    lines = []
    for row in qr.modules:
        line = "".join("██" if col else "  " for col in row)
        lines.append(line)
    return "\n".join(lines)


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
            # Generate permanent pairing credentials on creation
            passcode = random.randint(10000000, 99999999)
            discriminator = random.randint(1000, 3840)
            qr_str = f"MT:Y.K9042C00KA0648G00" # Standard test bridge payload
            commissioned_date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")

            return self.async_create_entry(
                title=user_input["name"],
                data={
                    **user_input,
                    "passcode": passcode,
                    "discriminator": discriminator,
                    "qr_code_str": qr_str,
                    "commissioned_date": commissioned_date,
                },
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
            if user_input.get("reset_qr"):
                # Reset barcode to start fresh
                new_passcode = random.randint(10000000, 99999999)
                new_disc = random.randint(1000, 3840)
                new_date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
                
                self.hass.config_entries.async_update_entry(
                    self._config_entry,
                    data={
                        **self._config_entry.data,
                        "passcode": new_passcode,
                        "discriminator": new_disc,
                        "commissioned_date": new_date,
                    }
                )

            self._selected_labels = user_input.get(CONF_SELECTED_LABELS, [])
            self._selected_devices = user_input.get(CONF_SELECTED_DEVICES, [])
            return await self.async_step_devices()

        devices = discover_devices(self.hass)
        device_options = {dev["id"]: dev["name"] for dev in sorted(devices, key=lambda x: x["name"])}

        label_registry = lr.async_get(self.hass)
        label_options = {label.label_id: label.name for label in label_registry.labels.values()}

        current_devices = self._config_entry.options.get(CONF_SELECTED_DEVICES, [])
        current_labels = self._config_entry.options.get(CONF_SELECTED_LABELS, [])

        # Fetch stats for bottom display
        passcode = self._config_entry.data.get("passcode", "N/A")
        qr_str = self._config_entry.data.get("qr_code_str", "MT:TEST")
        comm_date = self._config_entry.data.get("commissioned_date", "Unknown")
        exposed_count = len(self._config_entry.options.get("exposed_entities", []))
        
        ascii_qr = generate_ascii_qr(qr_str)

        status_markdown = (
            f"\n\n---\n"
            f"### Matter Bridge Status\n"
            f"- **Exposed Entities:** {exposed_count}\n"
            f"- **Commissioned Date:** {comm_date}\n"
            f"- **Pairing Passcode:** `{passcode}`\n\n"
            f"**Pairing QR Code:**\n"
            f"```\n{ascii_qr}\n```"
        )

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
                vol.Optional(
                    "reset_qr",
                    default=False,
                ): selector.BooleanSelector(),
            }
        )

        return self.async_show_form(
            step_id="init",
            data_schema=schema,
            description_placeholders={
                "step": f"Select labels/devices.{status_markdown}"
            },
        )

    async def async_step_devices(
        self,
        user_input=None,
    ):
        """Step 2: See and select clean Device Names."""
        all_devices = discover_devices(self.hass)
        
        target_device_ids = set(self._selected_devices)
        selected_labels_set = set(self._selected_labels)
        
        matched_devs = []
        for dev in all_devices:
            if dev["id"] in target_device_ids or any(l in selected_labels_set for l in dev.get("labels", [])):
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

        # Bottom stats
        passcode = self._config_entry.data.get("passcode", "N/A")
        comm_date = self._config_entry.data.get("commissioned_date", "Unknown")
        ascii_qr = generate_ascii_qr(self._config_entry.data.get("qr_code_str", "MT:TEST"))

        status_markdown = (
            f"\n\n---\n"
            f"### Matter Bridge Status\n"
            f"- **Commissioned Date:** {comm_date}\n"
            f"- **Pairing Passcode:** `{passcode}`\n\n"
            f"**Pairing QR Code:**\n"
            f"```\n{ascii_qr}\n```"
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
                "info": f"Select devices to expose:{status_markdown}"
            },
        )