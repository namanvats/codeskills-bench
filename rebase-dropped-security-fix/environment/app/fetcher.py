"""Content fetcher used by the downloader.

The real fetcher would hit the network; this one is an in-process
implementation that returns deterministic bytes so the test suite can
run offline.
"""

from app.errors import FetchFailed


class ContentFetcher:
    """Abstract base for any fetcher implementation."""

    def fetch(self, url: str) -> bytes:
        raise NotImplementedError


class StaticFetcher(ContentFetcher):
    """Return a fixed payload for every URL. Used in tests."""

    def __init__(self, payload: bytes = b"hello from the test fetcher\n") -> None:
        self.payload = payload

    def fetch(self, url: str) -> bytes:
        if not url:
            raise FetchFailed("empty URL")
        return self.payload


class DictFetcher(ContentFetcher):
    """Return a payload from an in-memory URL → bytes map."""

    def __init__(self, payloads: dict) -> None:
        self.payloads = payloads

    def fetch(self, url: str) -> bytes:
        if url not in self.payloads:
            raise FetchFailed(f"unknown url: {url!r}")
        return self.payloads[url]
