"""Integration entry point."""

from app.counter import Counter
from app.metrics import MetricsRegistry


def run_stress(counter: Counter, iterations: int) -> int:
    for _ in range(iterations):
        counter.increment()
    return counter.value()
