# Home Assistant Local Matter Bridge

A Home Assistant custom integration for exposing Home Assistant entities as Matter bridge devices through a native Home Assistant experience.

> Early development and research project.

---

## Overview

The goal of Local Matter Bridge is to provide a Home Assistant-native experience for publishing Home Assistant entities as Matter bridge endpoints.

Similar to HomeKit Bridge, users will be able to select entities and expose them as Matter devices for use with:

- Amazon Alexa
- Apple Home
- Google Home
- SmartThings
- Other Matter-compatible ecosystems

---

## Features

### Planned

- Native Home Assistant Integration
- Config Flow
- Entity Selection UI
- Persistent Storage
- Dynamic Matter Endpoint Mapping
- Local-Only Operation

### Current Status

✅ Repository Created

✅ Integration Skeleton

✅ Documentation

🚧 Config Flow

🚧 Entity Registry

🚧 Matter Research

---

## Installation

### Manual Installation

Copy:

```text
custom_components/local_matter_bridge
```

to:

```text
/config/custom_components/local_matter_bridge
```

Restart Home Assistant.

Navigate to:

```text
Settings
→ Devices & Services
→ Add Integration
```

Search for:

```text
Local Matter Bridge
```

---

## Development

Clone:

```bash
git clone https://github.com/Minnow1986/ha-local-matter-bridge.git
```

Checkout development branch:

```bash
git checkout develop
```

---

## Roadmap

### MVP

- [x] Repository Creation
- [x] Documentation
- [ ] Config Flow
- [ ] Persistent Storage
- [ ] Entity Picker
- [ ] Matter Endpoint Research
- [ ] Single Endpoint Proof of Concept

### Future

- [ ] Alexa Validation
- [ ] Google Home Validation
- [ ] Apple Home Validation

---

## License

MIT