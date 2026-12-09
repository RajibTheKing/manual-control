"""ZeroMQ display sink that publishes vehicle state to virtual-display-hmi.

Matches the wire format that project's ``zmq_client.py`` expects on its
vehicle-state SUB socket: a single-part UTF-8 JSON string with no topic
prefix, received by connecting to ``tcp://localhost:5556`` (by default), for
example::

    {"timestamp_monotonic_s": 12.345, "speed_kmh": 7.2, "direction": "forward",
     "gear": "D"}

This sink binds a PUB socket, matching the PUB/SUB convention already used
by virtual-traction-controller's ``command_publisher.py``.
"""

from __future__ import annotations

import json
import os

import zmq

from .base import DisplaySink

DEFAULT_ENDPOINT = "tcp://*:5556"
ENV_ENDPOINT = "MANUAL_CONTROL_VEHICLE_STATE_ENDPOINT"


class VirtualDisplayHmiSink(DisplaySink):
    def __init__(self, endpoint: str | None = None):
        self.endpoint = endpoint or os.environ.get(ENV_ENDPOINT, DEFAULT_ENDPOINT)
        self._context = zmq.Context.instance()
        self._socket = self._context.socket(zmq.PUB)
        self._socket.setsockopt(zmq.LINGER, 200)
        self._socket.setsockopt(zmq.SNDHWM, 10)
        self._socket.bind(self.endpoint)

    def publish(self, state: dict) -> None:
        try:
            self._socket.send_string(json.dumps(state), flags=zmq.NOBLOCK)
        except zmq.Again:
            pass  # slow/absent subscriber; drop rather than block

    def close(self) -> None:
        self._socket.close()
