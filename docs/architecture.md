# Architecture

## Vision

Convert Home Assistant entities into bridgeable Matter endpoints.

## Flow

Home Assistant Entity
        ↓
Local Matter Bridge
        ↓
Matter Endpoint
        ↓
Matter Controller

Examples:

- Alexa
- Apple Home
- Google Home
- SmartThings

## Supported Domains (Initial)

- light
- switch

## Future Domains

- fan
- cover
- lock
- scene
- script
- input_boolean
