from __future__ import annotations

import logging

from .config import ManualControlConfig
from .display_sinks.registry import create_display_sink
from .input_sources.registry import create_input_source
# from .vehicle_state import vehicle_state_from_command

logger = logging.getLogger("manual_control")


class ManualControlService:
    def __init__(self, config: ManualControlConfig | None = None):
        self.config = config or ManualControlConfig.from_env()
        self.input_source = create_input_source(self.config.input_source)
        self.display_sinks = [create_display_sink(name) for name in self.config.display_sinks]

    def start(self) -> None:
        logger.info("Input source: %s", self.config.input_source)
        logger.info("Display sink(s): %s", ", ".join(self.config.display_sinks))
        logger.info("Max speed mapping: %.1f km/h at full lever", self.config.max_speed_kmh)
        self.input_source.start(self._on_command)

    def stop(self) -> None:
        self.input_source.stop()
        for sink in self.display_sinks:
            sink.close()

    def _on_command(self, command: dict) -> None:
        # Requirement: log whatever is received from the traction controller,
        # unmodified, regardless of what we do with it afterwards.
        logger.info("Received traction command: %s", command)

        # state = vehicle_state_from_command(command, max_speed_kmh=self.config.max_speed_kmh)
        # logger.info("Publishing vehicle state: %s", state)
        # for sink in self.display_sinks:
        #     try:
        #         sink.publish(state)
        #     except Exception:
        #         logger.exception("Failed to publish vehicle state to %r", sink)
