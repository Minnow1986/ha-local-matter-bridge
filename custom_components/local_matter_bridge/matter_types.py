"""Matter device type definitions."""

from enum import Enum


class MatterType(str, Enum):
    LIGHT = "light"
    PLUG = "plug"
    SWITCH = "switch"
    FAN = "fan"
    LOCK = "lock"
    COVER = "cover"

    TEMPERATURE_SENSOR = "temperature_sensor"
    HUMIDITY_SENSOR = "humidity_sensor"

    MOTION_SENSOR = "motion_sensor"
    CONTACT_SENSOR = "contact_sensor"

    UNKNOWN = "unknown"
