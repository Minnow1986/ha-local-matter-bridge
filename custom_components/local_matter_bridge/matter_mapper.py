"""Map Home Assistant entities to Matter types."""

from .matter_types import MatterType


def get_matter_type(state) -> MatterType:
    """
    Determine Matter type from HA entity.
    """

    domain = state.domain

    attributes = state.attributes

    device_class = attributes.get("device_class")

    #
    # Lights
    #
    if domain == "light":
        return MatterType.LIGHT

    #
    # Fans
    #
    if domain == "fan":
        return MatterType.FAN

    #
    # Covers
    #
    if domain == "cover":
        return MatterType.COVER

    #
    # Locks
    #
    if domain == "lock":
        return MatterType.LOCK

    #
    # Switches
    #
    if domain == "switch":
        return MatterType.PLUG

    #
    # Numeric sensors
    #
    if domain == "sensor":

        if device_class == "temperature":
            return MatterType.TEMPERATURE_SENSOR

        if device_class == "humidity":
            return MatterType.HUMIDITY_SENSOR

    #
    # Binary Sensors
    #
    if domain == "binary_sensor":

        if device_class == "door":
            return MatterType.CONTACT_SENSOR

        if device_class == "window":
            return MatterType.CONTACT_SENSOR

        if device_class == "opening":
            return MatterType.CONTACT_SENSOR

        if device_class == "motion":
            return MatterType.MOTION_SENSOR

    return MatterType.UNKNOWN