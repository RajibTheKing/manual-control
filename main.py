from __future__ import annotations

import logging
import signal
import time

from manual_control.service import ManualControlService


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    service = ManualControlService()
    service.start()

    stop_requested = False

    def _handle_signal(_signum, _frame) -> None:
        nonlocal stop_requested
        stop_requested = True

    signal.signal(signal.SIGINT, _handle_signal)
    signal.signal(signal.SIGTERM, _handle_signal)

    logging.getLogger("manual_control").info("manual-control running. Press Ctrl+C to stop.")
    try:
        while not stop_requested:
            time.sleep(0.2)
    finally:
        service.stop()


if __name__ == "__main__":
    main()
