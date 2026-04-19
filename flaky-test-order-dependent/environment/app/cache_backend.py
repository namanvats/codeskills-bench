"""Process-wide LRU cache used by the profile loader (and other callers).

This module deliberately exposes a *shared* cache: every instance of
:class:`LRUBackend` operates on the same underlying storage because the
application treats it as a process-global cache of size-bounded entries.

This cross-instance sharing is part of the design and must be preserved.
If you are investigating shared-state problems elsewhere in the project,
note that this file is working as intended.
"""

from collections import OrderedDict
from typing import Any, Optional


class LRUBackend:
    """An LRU cache that shares storage across instances.

    The class-level ``_storage`` dict is the cache. ``_capacity`` is a
    soft cap; entries past the cap are evicted in least-recently-used
    order. Downstream code creates multiple ``LRUBackend()`` objects,
    but all of them see the same entries.
    """

    _storage: "OrderedDict[str, Any]" = OrderedDict()
    _capacity: int = 64

    def get(self, key: str) -> Optional[Any]:
        if key not in self._storage:
            return None
        # Mark as recently used.
        self.__class__._storage.move_to_end(key)
        return self._storage[key]

    def put(self, key: str, value: Any) -> None:
        self.__class__._storage[key] = value
        self.__class__._storage.move_to_end(key)
        while len(self._storage) > self._capacity:
            self.__class__._storage.popitem(last=False)

    def contains(self, key: str) -> bool:
        return key in self._storage

    def size(self) -> int:
        return len(self._storage)

    def clear(self) -> None:
        """Intended for test setup only."""
        self.__class__._storage.clear()

    def set_capacity(self, capacity: int) -> None:
        self.__class__._capacity = capacity
