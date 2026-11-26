# log-record-backpressure-signal-py

Monitors a log handler's queue depth and emits a structured warning event when depth crosses a configurable threshold.

## Usage

```python
from log_record_backpressure_signal_py import BackpressureSignal

signal = BackpressureSignal(threshold=100)

# Simulate a handler queue growing.
event = signal.update_depth(100)
if event:
    print(event)  # log record backpressure: queue depth 100 reached threshold 100

# No second warning while the queue stays at or above the threshold.
signal.update_depth(150)  # returns None

# Once the queue drains below the threshold, a new crossing warns again.
signal.update_depth(50)
event = signal.update_depth(100)
assert event is not None
```

## Why this library exists

Logging handlers often buffer records in a queue.  When the queue grows faster
than it drains, the process can exhaust memory or drop records.  A simple
threshold check that fires on every update is noisy: a queue hovering at the
limit produces a warning per record.  This library uses edge-triggered
hysteresis instead.  It emits one ``BackpressureEvent`` when the depth first
reaches the threshold, and stays quiet until the depth drops below the
threshold and crosses it again.  The trade-off is that a sustained backlog is
reported once, not continuously.  That is usually what you want from a
warning signal; if you need continuous reporting, a periodic sampler is a
better fit.

The signal is deliberately decoupled from any logging framework.  You call
``update_depth`` with the current queue length, which keeps the library
dependency-free and the behaviour deterministic.

## API

- ``BackpressureSignal(threshold, on_event=None)``
  - ``threshold``: positive integer depth at which a warning fires.
  - ``on_event``: optional callback receiving each ``BackpressureEvent``.
  - ``update_depth(depth)``: record the current depth; returns the emitted
    ``BackpressureEvent`` or ``None``.
  - ``events``: list of emitted events (empty if ``on_event`` was given).
  - ``threshold``: the configured threshold.
- ``BackpressureEvent``
  - ``depth``: queue depth when the threshold was crossed.
  - ``threshold``: the configured threshold.

## Edge cases

- ``threshold`` must be a positive ``int``; ``bool`` is rejected because it is
  an ``int`` subclass and almost certainly a mistake.
- ``depth`` must be a non-negative ``int``.
- The signal is edge-triggered, so a depth that stays at or above the
  threshold after the first crossing does not emit further events until it
  drops below and crosses again.
