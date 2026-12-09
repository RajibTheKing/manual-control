# manual-control

A headless backend process (no UI): it receives traction-controller commands
and publishes a unified vehicle state for display modules to consume. It is
the middle of the simulated vehicle stack:

- [virtual-traction-controller](../virtual-traction-controller) publishes
  lever/controller commands.
- `manual-control` (this project) consumes those commands, logs every one of
  them to the console, and publishes a unified vehicle-state message
  (speed, direction, gear).
- [virtual-display-hmi](../virtual-display-hmi) subscribes to that
  vehicle-state stream and renders it.
- `tcms` (separate project, planned) will be added later.

Every project runs independently in its own process; they only communicate
over ZeroMQ TCP sockets.

```
virtual-traction-controller --(ZMQ PUB/SUB, JSON)--> manual-control --(ZMQ PUB/SUB, JSON)--> virtual-display-hmi
```

manual-control has no UI of its own and intentionally has no UI
dependencies (e.g. no PySide6/Qt).

## Pluggable input source and display sink

Today the only hardware available is the virtual (simulated) traction
controller and the virtual (simulated) display. Later a physical traction
controller and a physical touchscreen display will be purchased. To avoid
rewriting manual-control when that happens, both ends are abstract
interfaces with swappable, independently configurable implementations:

- [`manual_control/input_sources/base.py`](manual_control/input_sources/base.py)
  defines `InputSource`, with `start(on_command)` / `stop()`. The active
  implementation is selected by name via
  [`manual_control/input_sources/registry.py`](manual_control/input_sources/registry.py):
  - `virtual_traction_controller` (default) — ZeroMQ SUB client of
    virtual-traction-controller
    ([`virtual_traction_controller.py`](manual_control/input_sources/virtual_traction_controller.py)).
  - `physical_traction_controller` — placeholder, raises `NotImplementedError`
    until real hardware exists
    ([`physical_traction_controller.py`](manual_control/input_sources/physical_traction_controller.py)).
- [`manual_control/display_sinks/base.py`](manual_control/display_sinks/base.py)
  defines `DisplaySink`, with `publish(state)` / `close()`. One or more
  implementations can be active at once (e.g. while transitioning from
  virtual to physical hardware), selected by name via
  [`manual_control/display_sinks/registry.py`](manual_control/display_sinks/registry.py):
  - `virtual_display_hmi` (default) — ZeroMQ PUB server for
    virtual-display-hmi
    ([`virtual_display_hmi.py`](manual_control/display_sinks/virtual_display_hmi.py)).
  - `physical_display` — placeholder, raises `NotImplementedError` until real
    hardware exists
    ([`physical_display.py`](manual_control/display_sinks/physical_display.py)).

[`manual_control/service.py`](manual_control/service.py) wires together
whichever input source and display sink(s) are configured; it only depends
on the abstract interfaces, so adding a new concrete source/sink is a matter
of implementing the class and registering it in its registry — no other code
needs to change.

## Configuration

All configuration is via environment variables, read in
[`manual_control/config.py`](manual_control/config.py):

| Variable                                | Default                      | Purpose                                                          |
|------------------------------------------|------------------------------|--------------------------------------------------------------------|
| `MANUAL_CONTROL_INPUT_SOURCE`            | `virtual_traction_controller`| Which `InputSource` to use (see registry above).                   |
| `MANUAL_CONTROL_DISPLAY_SINKS`           | `virtual_display_hmi`        | Comma-separated `DisplaySink` name(s) to use.                       |
| `MANUAL_CONTROL_MAX_SPEED_KMH`           | `30.0`                       | Speed mapped to full lever deflection (simulation placeholder).    |
| `MANUAL_CONTROL_TRACTION_ENDPOINT`       | `tcp://localhost:5555`       | Endpoint the virtual input source connects to (SUB).               |
| `MANUAL_CONTROL_VEHICLE_STATE_ENDPOINT`  | `tcp://*:5556`               | Endpoint the virtual display sink binds (PUB).                     |

## Run on Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python main.py
```

## Try it standalone (no other project running yet)

In two separate terminals:

```bash
python tools/fake_traction_controller_publisher.py
python main.py
```

You should see each received command, and the vehicle state derived from it,
logged to the console.

To see manual-control feed a real virtual-display-hmi instance, run
virtual-traction-controller, manual-control and virtual-display-hmi each in
their own terminal/venv — no code changes are needed as long as each uses its
default endpoints.

## Message formats

### Input: traction-controller command (consumed)

Single-part JSON string received from the configured input source, matching
virtual-traction-controller's `command_publisher.py` output, for example:

```json
{"controller": "virtual_traction_controller", "position": 0.35, "direction": "forward", "sensor_voltage_v": 3.2, "released": false}
```

Only `position` (a number in `[-1.0, 1.0]`) is required by
[`vehicle_state.py`](manual_control/vehicle_state.py); `direction`, if
present, is trusted as-is, otherwise it is derived from `position`. This
keeps the conversion logic working unchanged once a physical input source
supplies the same minimal shape.

### Output: vehicle state (published)

Single-part JSON string published to the configured display sink(s),
matching the shape virtual-display-hmi's `zmq_client.py` expects:

```json
{"timestamp_monotonic_s": 12.345, "source": "manual_control", "speed_kmh": 7.2, "direction": "forward", "gear": "D"}
```

## Tests

Pure logic (vehicle-state conversion, config parsing, registries) is covered
by `unittest`:

```bash
python -m unittest discover -s tests
```

## Safety

This prototype only logs and relays data between simulated processes; it
does not command a vehicle. A real integration needs independent safety
supervision, watchdogs, emergency braking, direction interlocks, input
validation and hardware-specific electrical isolation.
