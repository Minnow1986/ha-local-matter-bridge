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

- Native Home Assistant Integration
- Config Flow
- Entity Selection UI
- Persistent Storage
- Dynamic Matter Endpoint Mapping
- Local-Only Operation

## Current Progress

### Phase 1 - Discovery ✅

- Entity Discovery
- Device Discovery
- Availability Filtering
- Device Classification
- Persistent Storage

### Phase 2 - Device Selection ✅

- Select Device Service
- Persistent Device Storage
- Selected Device Reporting

### Phase 3 - In Progress 🚧

- Home Assistant Integration UI
- Options Flow Device Selection

### Future

- Device Profiles
- Matter Endpoint Generation
- Matter Bridge Publication
- Alexa Testing
- Apple Home Testing
- Google Home Testing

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
