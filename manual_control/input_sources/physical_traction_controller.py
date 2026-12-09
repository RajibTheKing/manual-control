"""Placeholder for a real, physically-wired traction controller.

No physical traction controller hardware exists yet. Once one is purchased,
implement ``start()``/``stop()`` here to read from its actual interface
(e.g. a CAN bus frame, a serial/UART line, or an ADC reading the controller's
sensor voltage) and call ``on_command()`` with a dict using the same keys as
``VirtualTractionControllerInputSource`` (at least ``position`` in
``[-1.0, 1.0]``, optionally ``direction``) so that ``vehicle_state.py`` and
the rest of manual-control do not need to change.

Activate it by setting ``MANUAL_CONTROL_INPUT_SOURCE=physical_traction_controller``
(see ``config.py``) once this class is implemented.
"""

from __future__ import annotations

from .base import InputSource, RawCommandHandler


class PhysicalTractionControllerInputSource(InputSource):
    def start(self, on_command: RawCommandHandler) -> None:
        raise NotImplementedError(
            "PhysicalTractionControllerInputSource is not implemented yet; "
            "no physical traction controller hardware is available."
        )

    def stop(self) -> None:
        pass
