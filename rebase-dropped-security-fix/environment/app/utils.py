"""Miscellaneous helpers used across the downloader package."""

from pathlib import Path
from typing import List


def list_downloaded(root: Path) -> List[Path]:
    """Return every file currently inside ``root`` (recursive)."""
    if not root.exists():
        return []
    return sorted(p for p in root.rglob("*") if p.is_file())


def clear_root(root: Path) -> int:
    """Remove every file under ``root`` and return the count removed."""
    if not root.exists():
        return 0
    removed = 0
    for path in root.rglob("*"):
        if path.is_file():
            path.unlink()
            removed += 1
    return removed
