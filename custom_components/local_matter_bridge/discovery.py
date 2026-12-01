"""Entity discovery."""

from .matter_mapper import get_matter_type
from .matter_types import MatterType


SUPPORTED_DOMAINS = {
    "light",
    "switch",
    "fan",
    "lock",
    "cover",
    "sensor",
    "binary_sensor",
}


def discover_entities(hass):

    results = []

    for state in hass.states.async_all():

        domain = state.domain

        if domain not in SUPPORTED_DOMAINS:
            continue

        matter_type = get_matter_type(state)

        if matter_type == MatterType.UNKNOWN:
            continue

        results.append(
            {
                "entity_id": state.entity_id,
                "name": state.name,
                "matter_type": matter_type.value,
            }
        )

    return results
