"""Abstract interface for anything that receives the unified vehicle state."""

from __future__ import annotations

from abc import ABC, abstractmethod


class DisplaySink(ABC):
    """Sends the unified vehicle state to a display.

    Concrete implementations translate the vehicle-state dict (see
    ``vehicle_state.py``) into whatever transport the target display
    expects (ZeroMQ JSON today for virtual-display-hmi, something else for a
    physical touchscreen later). Which concrete sink(s) are active is a
    configuration choice (see ``config.py`` and ``registry.py``); nothing
    else in manual-control needs to know which one is in use.
    """

    @abstractmethod
    def publish(self, state: dict) -> None:
        """Send the given vehicle-state dict to the display."""

    @abstractmethod
    def close(self) -> None:
        """Release any resources. Safe to call once."""
