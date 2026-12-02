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
    """Discover entities that can potentially be exposed as Matter."""

    results = []

    skipped_unavailable = 0
    skipped_unknown = 0
    skipped_unsupported = 0

    for state in hass.states.async_all():

        #
        # Skip unavailable entities
        #
        if state.state == "unavailable":
            skipped_unavailable += 1
            continue

        #
        # Skip unknown entities
        #
        if state.state == "unknown":
            skipped_unknown += 1
            continue

        #
        # Domain filtering
        #
        domain = state.domain

        if domain not in SUPPORTED_DOMAINS:
            skipped_unsupported += 1
            continue

        #
        # Matter type mapping
        #
        matter_type = get_matter_type(state)

        if matter_type == MatterType.UNKNOWN:
            skipped_unsupported += 1
            continue

        results.append(
            {
                "entity_id": state.entity_id,
                "name": state.name,
                "state": state.state,
                "matter_type": matter_type.value,
            }
        )

    return {
        "entities": results,
        "count": len(results),
        "skipped_unavailable": skipped_unavailable,
        "skipped_unknown": skipped_unknown,
        "skipped_unsupported": skipped_unsupported,
    }
