from __future__ import annotations

import os
from dataclasses import dataclass

# Which InputSource implementation to use. Must be a key registered in
# manual_control.input_sources.registry.
DEFAULT_INPUT_SOURCE = "virtual_traction_controller"
ENV_INPUT_SOURCE = "MANUAL_CONTROL_INPUT_SOURCE"

# Which DisplaySink implementation(s) to use, comma-separated. Must be keys
# registered in manual_control.display_sinks.registry. More than one sink can
# be active at once, e.g. to drive both the virtual HMI and a physical
# touchscreen during integration testing.
DEFAULT_DISPLAY_SINKS = ("virtual_display_hmi",)
ENV_DISPLAY_SINKS = "MANUAL_CONTROL_DISPLAY_SINKS"

# Full lever deflection (position == +-1.0) is mapped to this speed for the
# vehicle-state message. This is a placeholder mapping for the simulation and
# is not a specification of any real vehicle's performance.
DEFAULT_MAX_SPEED_KMH = 30.0
ENV_MAX_SPEED_KMH = "MANUAL_CONTROL_MAX_SPEED_KMH"


@dataclass(frozen=True)
class ManualControlConfig:
    input_source: str = DEFAULT_INPUT_SOURCE
    display_sinks: tuple[str, ...] = DEFAULT_DISPLAY_SINKS
    max_speed_kmh: float = DEFAULT_MAX_SPEED_KMH

    @classmethod
    def from_env(cls) -> "ManualControlConfig":
        input_source = os.environ.get(ENV_INPUT_SOURCE, DEFAULT_INPUT_SOURCE)
        sinks_raw = os.environ.get(ENV_DISPLAY_SINKS, ",".join(DEFAULT_DISPLAY_SINKS))
        display_sinks = tuple(name.strip() for name in sinks_raw.split(",") if name.strip())
        max_speed_kmh = float(os.environ.get(ENV_MAX_SPEED_KMH, DEFAULT_MAX_SPEED_KMH))
        return cls(
            input_source=input_source,
            display_sinks=display_sinks,
            max_speed_kmh=max_speed_kmh,
        )
