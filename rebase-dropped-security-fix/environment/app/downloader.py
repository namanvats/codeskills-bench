"""Public download entry point.

Writes bytes fetched by a :class:`ContentFetcher` to a destination
path inside the configured downloads root.
"""

from pathlib import Path

from app.config import ensure_downloads_root
from app.fetcher import ContentFetcher, StaticFetcher


def download(url: str, dest: str, fetcher: ContentFetcher = None) -> Path:
    """Fetch ``url`` and write the body to ``dest`` inside the downloads root.

    ``dest`` is interpreted relative to the downloads root when given
    as a relative path. Returns the absolute :class:`Path` written to.
    """
    root = ensure_downloads_root()
    fetcher = fetcher or StaticFetcher()
    payload = fetcher.fetch(url)

    candidate = Path(dest)
    if candidate.is_absolute():
        target = candidate
    else:
        target = root / candidate

    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(payload)
    return target


def download_many(items: list, fetcher: ContentFetcher = None) -> list:
    """Download a batch of ``(url, dest)`` pairs."""
    results = []
    for url, dest in items:
        results.append(download(url, dest, fetcher=fetcher))
    return results
