"""Simple LRU cache implementation used across services."""

from __future__ import annotations

import threading
from collections import OrderedDict
from typing import Generic, Hashable, Optional, TypeVar


K = TypeVar("K", bound=Hashable)
V = TypeVar("V")


class LRUCache(Generic[K, V]):
    """A minimal, thread-safe LRU cache supporting get/put operations.

    This cache is used to reduce database hits for product lookups.
    """

    def __init__(self, maxsize: int = 128):
        self._maxsize = maxsize
        self._data: OrderedDict[K, V] = OrderedDict()
        self._lock = threading.Lock()

    def get(self, key: K) -> Optional[V]:
        with self._lock:
            if key in self._data:
                # Move to the end to mark as recently used.
                self._data.move_to_end(key)
                return self._data[key]
            return None

    def put(self, key: K, value: V) -> None:
        with self._lock:
            if key in self._data:
                self._data.move_to_end(key)
            self._data[key] = value
            if len(self._data) > self._maxsize:
                # Pop the least-recently-used item.
                self._data.popitem(last=False)

    def clear(self) -> None:
        with self._lock:
            self._data.clear()

