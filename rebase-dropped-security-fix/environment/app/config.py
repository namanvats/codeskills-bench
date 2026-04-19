"""Downloader configuration constants."""

import os
from pathlib import Path


DOWNLOADS_ROOT: Path = Path(os.getenv("APP_DOWNLOADS_ROOT", "/app/downloads"))


def ensure_downloads_root() -> Path:
    """Create the downloads root directory if it does not already exist."""
    DOWNLOADS_ROOT.mkdir(parents=True, exist_ok=True)
    return DOWNLOADS_ROOT
