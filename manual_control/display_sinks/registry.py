"""Maps the configurable display-sink names to concrete DisplaySinks.

To add a new display sink (e.g. once physical touchscreen hardware exists):

1. Implement a new ``DisplaySink`` subclass in this package.
2. Add it to ``_REGISTRY`` below under a new name.
3. Select it by including ``<name>`` in
   ``MANUAL_CONTROL_DISPLAY_SINKS`` (see ``config.py``); more than one sink
   name can be active at once (comma-separated).

Nothing else in manual-control needs to change.
"""

from __future__ import annotations

from typing import Callable, Dict

from .base import DisplaySink
from .physical_display import PhysicalDisplaySink
from .virtual_display_hmi import VirtualDisplayHmiSink

_REGISTRY: Dict[str, Callable[[], DisplaySink]] = {
    "virtual_display_hmi": VirtualDisplayHmiSink,
    "physical_display": PhysicalDisplaySink,
}


def create_display_sink(name: str) -> DisplaySink:
    try:
        factory = _REGISTRY[name]
    except KeyError:
        valid = ", ".join(sorted(_REGISTRY))
        raise ValueError(f"Unknown display sink {name!r}; valid options: {valid}") from None
    return factory()


def available_display_sinks() -> list[str]:
    return sorted(_REGISTRY)
