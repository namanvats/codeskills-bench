"""Higher-level metrics API built on :class:`Counter`."""

from app.counter import Counter


class MetricsRegistry:
    def __init__(self) -> None:
        self._counters = {}

    def counter(self, name: str) -> Counter:
        if name not in self._counters:
            self._counters[name] = Counter()
        return self._counters[name]

    def snapshot(self) -> dict:
        return {name: counter.value() for name, counter in self._counters.items()}
