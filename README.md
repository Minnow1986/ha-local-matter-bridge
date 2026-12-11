# Home Assistant Local Matter Bridge

A Home Assistant custom integration for exposing Home Assistant entities as Matter bridge devices through a native Home Assistant experience.

---

## Overview

The goal of Local Matter Bridge is to provide a Home Assistant-native experience for publishing Home Assistant entities as Matter bridge endpoints.

Similar to HomeKit Bridge, users are able to create multiple independent bridge instances, select devices/labels, and expose them as Matter devices for use with:

- Amazon Alexa
- Apple Home
- Google Home
- SmartThings
- Other Matter-compatible ecosystems

---

## Features

### Implemented

- Native Home Assistant Integration: Multi-instance support (e.g., separate Z-Wave and Zigbee bridges).
- Smart Filtering: Automatically filters out configuration/diagnostic clutter and exposes only active, enabled, and visible primary control entities.
- Label & Device Selection UI: Two-step configuration flow to select labels/devices and review clean device names.
- Persistent Pairing Info: Displays an embedded QR Code image, Passcode, Discriminator, Commissioned Date, and Exposed Entity Count directly inside the configuration popup.
- Reset Capability: Option to reset the QR code and pairing credentials to start fresh.

---

## Installation

### Manual Installation

Copy:
custom_components/local_matter_bridge

to:
/config/custom_components/local_matter_bridge

Restart Home Assistant.

Navigate to:
Settings → Devices & Services → Add Integration

Search for:
Local Matter Bridge

---

## Configuration & Usage

1. Add Bridge: Add a new instance (e.g., "Z-Wave Matter Hub").
2. Configure: Click the configure wheel.
3. Select Scope: Choose Home Assistant Labels or specific Devices.
4. Review Devices: Review the clean list of discovered devices and their primary controls.
5. Pair: Scan the embedded QR Code directly from the bottom of the configuration popup using your preferred smart home ecosystem app (Google Home, Apple Home, Alexa).

---

## Development

Clone:
git clone https://github.com/Minnow1986/ha-local-matter-bridge.git

Checkout development branch:
git checkout develop

---

## License
MIT.
