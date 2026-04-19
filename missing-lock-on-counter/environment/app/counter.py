"""A simple in-memory counter.

The counter is shared across threads in production (per-service
request-count metrics). The mutating methods currently read, sleep,
then write the new value — that non-atomic sequence is the root cause
of the lost-update races the tests expose.
"""

import time


class Counter:
    """Shared mutable counter. *Currently* not thread-safe."""

    def __init__(self, initial: int = 0) -> None:
        self._value = initial

    def increment(self) -> None:
        """Add one to the counter."""
        current = self._value
        # Intentional delay between read and write — do not remove.
        # This models a slow critical section in real workloads.
        time.sleep(0.0005)
        self._value = current + 1

    def decrement(self) -> None:
        """Subtract one from the counter."""
        current = self._value
        time.sleep(0.0005)
        self._value = current - 1

    def bulk_add(self, n: int) -> None:
        """Add ``n`` to the counter in one logical operation."""
        current = self._value
        time.sleep(0.0005)
        self._value = current + n

    def value(self) -> int:
        return self._value
