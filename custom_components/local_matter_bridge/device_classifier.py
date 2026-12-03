"""Device classification."""

from enum import Enum


class DeviceClassification(str, Enum):
    CONTROL = "control"
    SENSOR = "sensor"
    HYBRID = "hybrid"
    INFRASTRUCTURE = "infrastructure"


CONTROL_DOMAINS = {
    "light",
    "switch",
    "lock",
    "cover",
    "fan",
}

SENSOR_DOMAINS = {
    "sensor",
    "binary_sensor",
}


def classify_device(device):
    """Classify a device."""

    has_control = False
    has_sensor = False

    for entity in device["entities"]:

        domain = entity["domain"]

        if domain in CONTROL_DOMAINS:
            has_control = True

        if domain in SENSOR_DOMAINS:
            has_sensor = True

    if has_control and has_sensor:
        return DeviceClassification.HYBRID

    if has_control:
        return DeviceClassification.CONTROL

    if has_sensor:
        return DeviceClassification.SENSOR

    return DeviceClassification.INFRASTRUCTURE
