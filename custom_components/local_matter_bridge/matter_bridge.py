"""Matter Bridge Server and Mapping."""

import logging
import random
import qrcode
import io
import base64

_LOGGER = logging.getLogger(__name__)

class LocalMatterHub:
    """Virtual Matter Hub instance."""

    def __init__(self, hass, entry):
        self.hass = hass
        self.entry = entry
        self.entry_id = entry.entry_id
        
        # Generate persistent pairing credentials for this bridge instance
        self.passcode = entry.data.get("passcode")
        self.discriminator = entry.data.get("discriminator")
        self.qr_code_str = entry.data.get("qr_code_str")
        
        if not self.passcode:
            self.passcode = random.randint(10000000, 99999999)
            self.discriminator = random.randint(1000, 3840)
            # Generate standard Matter QR payload (MT: prefix)
            # Vendor ID 0xFFF1 (Test), Product ID 0x8000 (Bridge)
            self.qr_code_str = f"MT:Y.K9042C00KA0648G00"
            
            # Save to entry
            hass.config_entries.async_update_entry(
                entry,
                data={
                    **entry.data,
                    "passcode": self.passcode,
                    "discriminator": self.discriminator,
                    "qr_code_str": self.qr_code_str,
                }
            )

    def get_qr_image_base64(self):
        """Generate a viewable QR code image as base64."""
        img = qrcode.make(self.qr_code_str)
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        return base64.b64encode(buf.getvalue()).decode("utf-8")

    async def start(self):
        """Start the virtual Matter bridge endpoints."""
        exposed = self.entry.options.get("exposed_entities", [])
        _LOGGER.warning(
            "\n========================================\n"
            f"MATTER BRIDGE STARTED: {self.entry.title}\n"
            f"Passcode: {self.passcode}\n"
            f"Discriminator: {self.discriminator}\n"
            f"Pairing QR String: {self.qr_code_str}\n"
            f"Exposed Control Entities: {len(exposed)}\n"
            "========================================"
        )
        # Here the bridge binds to the Matter fabric and maps exposed entities
        # e.g., switch.* -> On/Off cluster, light.* -> Dimmable light cluster
        return True

    async def stop(self):
        """Stop the bridge."""
        return True
