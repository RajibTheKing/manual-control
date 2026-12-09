from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Callable

# Called once per received command with the raw payload dict, exactly as
# produced by the concrete source (e.g. decoded JSON from ZeroMQ).
RawCommandHandler = Callable[[dict], None]


class InputSource(ABC):
    """Supplies traction-controller commands to manual-control.

    Concrete implementations translate whatever transport/protocol they use
    (ZeroMQ today, CAN bus/serial for a physical controller later) into the
    same raw command dict and hand each one to the registered handler. Which
    concrete source is active is a configuration choice (see ``config.py``
    and ``registry.py``); nothing else in manual-control needs to know which
    one is in use.
    """

    @abstractmethod
    def start(self, on_command: RawCommandHandler) -> None:
        """Begin receiving commands, calling ``on_command(payload)`` for each one.

        Must not block the caller; implementations run their own background
        thread (or equivalent) internally.
        """

    @abstractmethod
    def stop(self) -> None:
        """Stop receiving and release any resources. Safe to call once."""
