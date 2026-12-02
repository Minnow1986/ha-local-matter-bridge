"""Dynamic logger management."""

import logging

_LOGGER = logging.getLogger(
    "custom_components.local_matter_bridge"
)

LEVELS = {
    "DEBUG": logging.DEBUG,
    "INFO": logging.INFO,
    "WARNING": logging.WARNING,
    "ERROR": logging.ERROR,
}


def set_level(level: str):
    """Set runtime log level."""

    _LOGGER.setLevel(
        LEVELS.get(
            level.upper(),
            logging.INFO,
        )
    )


def get_level():
    """Return current log level."""

    return logging.getLevelName(
        _LOGGER.level
    )
