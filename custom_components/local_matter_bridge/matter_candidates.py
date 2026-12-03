"""Matter candidate evaluation."""


SUPPORTED_DOMAINS = {
    "light",
    "switch",
    "fan",
    "lock",
    "cover",
    "binary_sensor",
    "sensor",
}


def is_candidate(device):
    """Determine if a device is a Matter candidate."""

    for entity in device["entities"]:

        domain = entity["domain"]

        if domain in SUPPORTED_DOMAINS:
            return True

    return False


def get_candidates(devices):
    """Return candidate Matter devices."""

    candidates = []

    for device in devices:

        if is_candidate(device):
            candidates.append(device)

    return candidates
