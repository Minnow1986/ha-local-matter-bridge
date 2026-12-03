"""Matter candidate evaluation."""

from .device_classifier import (
    DeviceClassification,
    classify_device,
)


def get_candidates(devices):
    """Return Matter candidate devices."""

    candidates = []

    for device in devices:

        classification = classify_device(
            device
        )

        if classification in (
            DeviceClassification.CONTROL,
            DeviceClassification.SENSOR,
            DeviceClassification.HYBRID,
        ):

            device["classification"] = (
                classification.value
            )

            candidates.append(
                device
            )

    return candidates