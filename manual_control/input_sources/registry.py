"""Maps the configurable input-source name to a concrete InputSource.

To add a new input source (e.g. once physical controller hardware exists):

1. Implement a new ``InputSource`` subclass in this package.
2. Add it to ``_REGISTRY`` below under a new name.
3. Select it with ``MANUAL_CONTROL_INPUT_SOURCE=<name>`` (see ``config.py``).

Nothing else in manual-control needs to change.
"""

from __future__ import annotations

from typing import Callable, Dict

from .base import InputSource
from .physical_traction_controller import PhysicalTractionControllerInputSource
from .virtual_traction_controller import VirtualTractionControllerInputSource

_REGISTRY: Dict[str, Callable[[], InputSource]] = {
    "virtual_traction_controller": VirtualTractionControllerInputSource,
    "physical_traction_controller": PhysicalTractionControllerInputSource,
}


def create_input_source(name: str) -> InputSource:
    try:
        factory = _REGISTRY[name]
    except KeyError:
        valid = ", ".join(sorted(_REGISTRY))
        raise ValueError(f"Unknown input source {name!r}; valid options: {valid}") from None
    return factory()


def available_input_sources() -> list[str]:
    return sorted(_REGISTRY)
