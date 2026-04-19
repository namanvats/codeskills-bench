"""Verifier tests for the missing-lock task."""

import threading

import pytest

from app.counter import Counter
from app.main import run_stress
from app.metrics import MetricsRegistry


# ---------------------------------------------------------------------------
# Single-threaded sanity
# ---------------------------------------------------------------------------


def test_initial_value_is_zero():
    assert Counter().value() == 0


def test_initial_value_override():
    assert Counter(initial=10).value() == 10


def test_increment_single_thread():
    counter = Counter()
    for _ in range(5):
        counter.increment()
    assert counter.value() == 5


def test_decrement_single_thread():
    counter = Counter(initial=10)
    for _ in range(3):
        counter.decrement()
    assert counter.value() == 7


def test_bulk_add_single_thread():
    counter = Counter()
    counter.bulk_add(42)
    assert counter.value() == 42


# ---------------------------------------------------------------------------
# Concurrent increment — the race the task exposes
# ---------------------------------------------------------------------------


def _run_concurrent(target, threads_count: int, iterations: int):
    threads = []
    for _ in range(threads_count):
        threads.append(threading.Thread(target=lambda: [target() for _ in range(iterations)]))
    for t in threads:
        t.start()
    for t in threads:
        t.join()


def test_concurrent_increments_do_not_lose_updates():
    counter = Counter()
    _run_concurrent(counter.increment, threads_count=10, iterations=20)
    assert counter.value() == 200


def test_concurrent_decrements_do_not_lose_updates():
    counter = Counter(initial=200)
    _run_concurrent(counter.decrement, threads_count=10, iterations=20)
    assert counter.value() == 0


def test_concurrent_mixed_increment_decrement_balance():
    counter = Counter()
    _run_concurrent(counter.increment, threads_count=5, iterations=40)
    _run_concurrent(counter.decrement, threads_count=5, iterations=40)
    assert counter.value() == 0


def test_concurrent_bulk_adds_sum_correctly():
    counter = Counter()
    threads = [
        threading.Thread(target=lambda i=i: counter.bulk_add(i))
        for i in range(1, 11)
    ]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert counter.value() == sum(range(1, 11))


# ---------------------------------------------------------------------------
# Metrics registry path
# ---------------------------------------------------------------------------


def test_registry_counter_is_shared_per_name():
    registry = MetricsRegistry()
    first = registry.counter("requests")
    second = registry.counter("requests")
    assert first is second


def test_registry_concurrent_increments_on_named_counter():
    registry = MetricsRegistry()
    _run_concurrent(
        lambda: registry.counter("requests").increment(),
        threads_count=8,
        iterations=25,
    )
    assert registry.counter("requests").value() == 200


def test_registry_snapshot_reports_counter_value():
    registry = MetricsRegistry()
    registry.counter("a").increment()
    registry.counter("a").increment()
    registry.counter("b").bulk_add(10)
    assert registry.snapshot() == {"a": 2, "b": 10}


# ---------------------------------------------------------------------------
# Reads remain correct under writes
# ---------------------------------------------------------------------------


def test_value_returns_int_under_concurrent_writes():
    counter = Counter()
    reader_values = []

    def reader():
        for _ in range(100):
            reader_values.append(counter.value())

    def writer():
        for _ in range(100):
            counter.increment()

    r = threading.Thread(target=reader)
    w = threading.Thread(target=writer)
    r.start()
    w.start()
    r.join()
    w.join()

    assert all(isinstance(v, int) for v in reader_values)


def test_run_stress_total():
    counter = Counter()
    result = run_stress(counter, iterations=30)
    assert result == 30
