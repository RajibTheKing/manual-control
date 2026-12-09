from __future__ import annotations

import time

# Full lever deflection (position == +-1.0) maps to this speed. Overridable
# via ManualControlConfig.max_speed_kmh / MANUAL_CONTROL_MAX_SPEED_KMH; this
# default is a simulation placeholder, not a real vehicle specification.
DEFAULT_MAX_SPEED_KMH = 30.0

# Positions within +-NEUTRAL_DEADBAND of zero are treated as neutral, matching
# the deadband convention already used by virtual-traction-controller.
NEUTRAL_DEADBAND = 0.005

_GEAR_BY_DIRECTION = {"forward": "D", "reverse": "R", "neutral": "N"}


def direction_from_position(position: float) -> str:
    if position > NEUTRAL_DEADBAND:
        return "forward"
    if position < -NEUTRAL_DEADBAND:
        return "reverse"
    return "neutral"


def gear_from_direction(direction: str) -> str:
    return _GEAR_BY_DIRECTION.get(direction, "N")


def vehicle_state_from_command(command: dict, max_speed_kmh: float = DEFAULT_MAX_SPEED_KMH) -> dict:
    position = max(-1.0, min(1.0, float(command.get("position", 0.0))))
    direction = command.get("direction") or direction_from_position(position)
    speed_kmh = abs(position) * max_speed_kmh
    return {
        "timestamp_monotonic_s": round(time.monotonic(), 6),
        "source": "manual_control",
        "speed_kmh": round(speed_kmh, 3),
        "direction": direction,
        "gear": gear_from_direction(direction),
    }
