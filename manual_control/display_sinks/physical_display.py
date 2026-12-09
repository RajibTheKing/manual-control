"""Placeholder for a real, physically-wired touchscreen display.

No physical display hardware exists yet. Once one is purchased, implement
``publish()``/``close()`` here to drive its actual interface (e.g. a local
IPC channel, a vendor SDK, or a different wire protocol). It should accept
the same vehicle-state dict shape produced by ``vehicle_state.py`` so the
rest of manual-control does not need to change.

Activate it by adding ``physical_display`` to
``MANUAL_CONTROL_DISPLAY_SINKS`` (see ``config.py``) once this class is
implemented.
"""

from __future__ import annotations

from .base import DisplaySink


class PhysicalDisplaySink(DisplaySink):
    def publish(self, state: dict) -> None:
        raise NotImplementedError(
            "PhysicalDisplaySink is not implemented yet; no physical display "
            "hardware is available."
        )

    def close(self) -> None:
        pass
