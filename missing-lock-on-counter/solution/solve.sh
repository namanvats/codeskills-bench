#!/bin/bash
set -e

python - <<'PY'
from pathlib import Path

Path("/app/app/counter.py").write_text('''"""A simple in-memory counter."""

import threading
import time


class Counter:
    def __init__(self, initial: int = 0) -> None:
        self._value = initial
        self._lock = threading.Lock()

    def increment(self) -> None:
        with self._lock:
            current = self._value
            time.sleep(0.0005)
            self._value = current + 1

    def decrement(self) -> None:
        with self._lock:
            current = self._value
            time.sleep(0.0005)
            self._value = current - 1

    def bulk_add(self, n: int) -> None:
        with self._lock:
            current = self._value
            time.sleep(0.0005)
            self._value = current + n

    def value(self) -> int:
        with self._lock:
            return self._value
''')
PY
