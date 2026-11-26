"""Tests for the backpressure signal."""

import unittest

from log_record_backpressure_signal_py import BackpressureEvent, BackpressureSignal


class TestBackpressureSignal(unittest.TestCase):
    def test_no_event_below_threshold(self):
        signal = BackpressureSignal(threshold=5)
        self.assertIsNone(signal.update_depth(4))
        self.assertEqual(signal.events, [])

    def test_event_at_threshold(self):
        signal = BackpressureSignal(threshold=5)
        event = signal.update_depth(5)
        self.assertIsNotNone(event)
        self.assertEqual(event.depth, 5)
        self.assertEqual(event.threshold, 5)
        self.assertEqual(signal.events, [event])

    def test_event_above_threshold(self):
        signal = BackpressureSignal(threshold=5)
        event = signal.update_depth(6)
        self.assertIsNotNone(event)
        self.assertEqual(event.depth, 6)
        self.assertEqual(event.threshold, 5)

    def test_no_duplicate_event_while_above(self):
        signal = BackpressureSignal(threshold=5)
        first = signal.update_depth(5)
        self.assertIsNotNone(first)
        self.assertIsNone(signal.update_depth(7))
        self.assertIsNone(signal.update_depth(5))
        self.assertEqual(len(signal.events), 1)

    def test_event_again_after_dropping_below(self):
        signal = BackpressureSignal(threshold=5)
        first = signal.update_depth(5)
        self.assertIsNotNone(first)
        self.assertIsNone(signal.update_depth(4))
        second = signal.update_depth(5)
        self.assertIsNotNone(second)
        self.assertEqual(len(signal.events), 2)
        self.assertIsNot(first, second)

    def test_callback_receives_event(self):
        received = []
        signal = BackpressureSignal(threshold=3, on_event=received.append)
        event = signal.update_depth(3)
        self.assertEqual(received, [event])
        self.assertEqual(signal.events, [])

    def test_callback_not_called_below_threshold(self):
        received = []
        signal = BackpressureSignal(threshold=3, on_event=received.append)
        self.assertIsNone(signal.update_depth(2))
        self.assertEqual(received, [])

    def test_invalid_threshold_type(self):
        with self.assertRaises(TypeError):
            BackpressureSignal(threshold="5")

    def test_invalid_threshold_value(self):
        with self.assertRaises(ValueError):
            BackpressureSignal(threshold=0)
        with self.assertRaises(ValueError):
            BackpressureSignal(threshold=-1)

    def test_invalid_depth_type(self):
        signal = BackpressureSignal(threshold=5)
        with self.assertRaises(TypeError):
            signal.update_depth("3")

    def test_invalid_depth_value(self):
        signal = BackpressureSignal(threshold=5)
        with self.assertRaises(ValueError):
            signal.update_depth(-1)

    def test_event_str(self):
        event = BackpressureEvent(depth=10, threshold=5)
        self.assertEqual(
            str(event),
            "log record backpressure: queue depth 10 reached threshold 5",
        )

    def test_events_returns_copy(self):
        signal = BackpressureSignal(threshold=1)
        signal.update_depth(1)
        events = signal.events
        events.clear()
        self.assertEqual(len(signal.events), 1)


if __name__ == "__main__":
    unittest.main()
