"""Matter Bridge Server and Mapping."""

import logging
import random
import qrcode
import os

_LOGGER = logging.getLogger(__name__)

class LocalMatterHub:
    """Virtual Matter Hub instance."""

    def __init__(self, hass, entry):
        self.hass = hass
        self.entry = entry
        self.entry_id = entry.entry_id
        
        self.passcode = entry.data.get("passcode")
        self.discriminator = entry.data.get("discriminator")
        self.qr_code_str = entry.data.get("qr_code_str")
        self.is_commissioned = entry.data.get("is_commissioned", False)
        
        if not self.passcode:
            self.passcode = random.randint(10000000, 99999999)
            self.discriminator = random.randint(1000, 3840)
            self.qr_code_str = f"MT:Y.K9042C00KA0648G00"
            
            hass.config_entries.async_update_entry(
                entry,
                data={
                    **entry.data,
                    "passcode": self.passcode,
                    "discriminator": self.discriminator,
                    "qr_code_str": self.qr_code_str,
                    "is_commissioned": False,
                }
            )

    def ensure_www_dir(self):
        """Ensure /config/www exists."""
        www_path = self.hass.config.path("www")
        if not os.path.exists(www_path):
            os.makedirs(www_path, exist_ok=True)
        return www_path

    def generate_qr_file(self):
        """Generate QR image file in /www and return local URL."""
        if self.is_commissioned:
            self.delete_qr_file()
            return None

        www_path = self.ensure_www_dir()
        filename = f"matter_qr_{self.entry_id}.png"
        filepath = os.path.join(www_path, filename)
        
        img = qrcode.make(self.qr_code_str)
        img.save(filepath)
        
        # Return URL accessible by HA frontend
        return f"/local/{filename}"

    def delete_qr_file(self):
        """Delete the QR image file."""
        www_path = self.hass.config.path("www")
        filepath = os.path.join(www_path, f"matter_qr_{self.entry_id}.png")
        if os.path.exists(filepath):
            try:
                os.remove(filepath)
            except OSError:
                pass

    async def notify_qr(self):
        """Send persistent notification with QR image."""
        if self.is_commissioned:
            await self.hass.services.async_call(
                "persistent_notification",
                "dismiss",
                {"notification_id": f"matter_qr_{self.entry_id}"}
            )
            self.delete_qr_file()
            return

        img_url = self.generate_qr_file()
        if img_url:
            message = (
                f"Scan this QR code to commission **{self.entry.title}**:\n\n"
                f"![QR Code]({img_url})\n\n"
                f"**Passcode:** `{self.passcode}`\n"
                f"**Discriminator:** `{self.discriminator}`"
            )
            await self.hass.services.async_call(
                "persistent_notification",
                "create",
                {
                    "title": f"Matter Pairing: {self.entry.title}",
                    "message": message,
                    "notification_id": f"matter_qr_{self.entry_id}",
                }
            )

    def mark_commissioned(self):
        """Mark as commissioned and clean up notification/image."""
        self.is_commissioned = True
        self.hass.config_entries.async_update_entry(
            self.entry,
            data={**self.entry.data, "is_commissioned": True}
        )
        self.delete_qr_file()
        self.hass.async_create_task(
            self.hass.services.async_call(
                "persistent_notification",
                "dismiss",
                {"notification_id": f"matter_qr_{self.entry_id}"}
            )
        )

    async def start(self):
        """Start bridge and trigger notification if uncommissioned."""
        await self.notify_qr()
        return True

    async def stop(self):
        """Stop bridge."""
        return True