"""Integration entry point."""

from pathlib import Path

from app.config import ensure_downloads_root
from app.downloader import download, download_many
from app.fetcher import StaticFetcher


def run_default_download(url: str, dest: str) -> Path:
    """Call :func:`download` with the default :class:`StaticFetcher`."""
    ensure_downloads_root()
    return download(url, dest, fetcher=StaticFetcher())
