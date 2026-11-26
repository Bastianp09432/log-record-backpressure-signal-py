"""Public API for log-record-backpressure-signal-py.

This package monitors a log handler's queue depth and emits a structured
warning event when the depth crosses a configurable threshold.
"""

from .core import BackpressureSignal, BackpressureEvent

__all__ = ["BackpressureSignal", "BackpressureEvent"]
