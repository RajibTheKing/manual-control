from __future__ import annotations

import json
import os
import threading

import zmq

from .base import InputSource, RawCommandHandler

DEFAULT_ENDPOINT = "tcp://localhost:5555"
ENV_ENDPOINT = "MANUAL_CONTROL_TRACTION_ENDPOINT"

# How often the background thread wakes up to check its stop flag while
# waiting for new messages.
POLL_TIMEOUT_MS = 200


class VirtualTractionControllerInputSource(InputSource):
    def __init__(self, endpoint: str | None = None):
        self.endpoint = endpoint or os.environ.get(ENV_ENDPOINT, DEFAULT_ENDPOINT)
        self._context = zmq.Context.instance()
        self._socket: zmq.Socket | None = None
        self._thread: threading.Thread | None = None
        self._running = False

    def start(self, on_command: RawCommandHandler) -> None:
        self._socket = self._context.socket(zmq.SUB)
        self._socket.setsockopt(zmq.RCVHWM, 100)
        self._socket.setsockopt_string(zmq.SUBSCRIBE, "")
        self._socket.connect(self.endpoint)
        self._running = True
        self._thread = threading.Thread(
            target=self._run,
            args=(on_command,),
            name="virtual-traction-controller-input",
            daemon=True,
        )
        self._thread.start()

    def _run(self, on_command: RawCommandHandler) -> None:
        poller = zmq.Poller()
        poller.register(self._socket, zmq.POLLIN)
        while self._running:
            events = dict(poller.poll(POLL_TIMEOUT_MS))
            if self._socket not in events:
                continue
            try:
                message = self._socket.recv_string(flags=zmq.NOBLOCK)
            except zmq.Again:
                continue
            try:
                payload = json.loads(message)
            except json.JSONDecodeError:
                continue
            on_command(payload)

    def stop(self) -> None:
        self._running = False
        if self._thread is not None:
            self._thread.join(timeout=1.0)
            self._thread = None
        if self._socket is not None:
            self._socket.close(linger=0)
            self._socket = None
