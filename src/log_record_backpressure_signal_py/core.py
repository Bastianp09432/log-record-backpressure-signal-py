"""Core implementation of the backpressure signal.

The signal is intentionally simple: it tracks the current queue depth and
emits a single warning event the first time depth reaches or exceeds a
threshold.  It does not emit again until the depth has dropped below the
threshold and then crossed it again.  This hysteresis avoids a flood of
warnings when the depth hovers around the threshold.

The depth is supplied by the caller via ``update_depth``.  This keeps the
library independent of any particular logging framework and makes the
behaviour deterministic and easy to test.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, List, Optional


@dataclass(frozen=True)
class BackpressureEvent:
    """A structured warning emitted when the queue depth crosses the threshold.

    Attributes:
        depth: The queue depth at the moment the threshold was crossed.
        threshold: The configured threshold that was crossed.
    """

    depth: int
    threshold: int

    def __str__(self) -> str:
        return (
            f"log record backpressure: queue depth {self.depth} "
            f"reached threshold {self.threshold}"
        )


class BackpressureSignal:
    """Monitors a queue depth and emits a warning event on threshold crossing.

    The signal is edge-triggered: it fires once when the depth first reaches
    the threshold, and will not fire again until the depth has fallen below
    the threshold and then reached it again.  This is a deliberate trade-off:
    it prevents an alert storm while still guaranteeing that a sustained
    backlog is reported at least once.

    Args:
        threshold: The depth at which a warning is emitted.  Must be positive.
        on_event: Optional callback invoked with a ``BackpressureEvent`` each
            time the threshold is crossed.  If omitted, events are collected
            in the ``events`` list.

    Raises:
        ValueError: If ``threshold`` is not a positive integer.
    """

    def __init__(
        self,
        threshold: int,
        on_event: Optional[Callable[[BackpressureEvent], None]] = None,
    ) -> None:
        if not isinstance(threshold, int) or isinstance(threshold, bool):
            raise TypeError("threshold must be an int")
        if threshold <= 0:
            raise ValueError("threshold must be positive")
        self._threshold = threshold
        self._on_event = on_event
        self._events: List[BackpressureEvent] = []
        self._above = False

    @property
    def threshold(self) -> int:
        """The configured threshold."""
        return self._threshold

    @property
    def events(self) -> List[BackpressureEvent]:
        """All events emitted so far, in order.

        This list is only populated when no ``on_event`` callback was given.
        """
        return list(self._events)

    def update_depth(self, depth: int) -> Optional[BackpressureEvent]:
        """Record the current queue depth.

        If the depth crosses the threshold from below, a warning event is
        emitted and returned.  Otherwise ``None`` is returned.

        Args:
            depth: The current number of queued log records.  Must be >= 0.

        Returns:
            The emitted ``BackpressureEvent``, or ``None`` if no event fired.

        Raises:
            ValueError: If ``depth`` is negative.
        """
        if not isinstance(depth, int) or isinstance(depth, bool):
            raise TypeError("depth must be an int")
        if depth < 0:
            raise ValueError("depth must be non-negative")

        event: Optional[BackpressureEvent] = None
        if depth >= self._threshold and not self._above:
            self._above = True
            event = BackpressureEvent(depth=depth, threshold=self._threshold)
            if self._on_event is not None:
                self._on_event(event)
            else:
                self._events.append(event)
        elif depth < self._threshold:
            self._above = False

        return event
