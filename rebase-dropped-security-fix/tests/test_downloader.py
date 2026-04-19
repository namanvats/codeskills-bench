"""Verifier tests for the rebase-dropped-security-fix task.

Three axes:

  1. The happy path still works — a normal relative destination inside
     the downloads root writes the fetched bytes as expected.
  2. Path-traversal attacks via ``..`` segments are rejected.
  3. Absolute paths pointing outside the root are rejected.

The fix is visible in a previous commit on the ``main`` branch; the
current HEAD silently dropped it during a rebase.
"""

import shutil
from pathlib import Path

import pytest

from app.config import DOWNLOADS_ROOT, ensure_downloads_root
from app.downloader import download, download_many
from app.errors import UnsafeDestination
from app.fetcher import DictFetcher, StaticFetcher


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture(autouse=True)
def _clean_root(tmp_path, monkeypatch):
    """Isolate each test to its own downloads root."""
    monkeypatch.setattr("app.config.DOWNLOADS_ROOT", tmp_path)
    monkeypatch.setattr("app.downloader.ensure_downloads_root", lambda: tmp_path)
    monkeypatch.setattr(
        "app.paths.DOWNLOADS_ROOT", tmp_path, raising=False
    )
    yield


# ---------------------------------------------------------------------------
# 1. Happy path
# ---------------------------------------------------------------------------


def test_relative_path_inside_root_is_written(tmp_path):
    target = download("http://example.com/x", "file.bin")
    assert target.exists()
    assert target.read_bytes() == b"hello from the test fetcher\n"
    assert target.parent == tmp_path


def test_nested_relative_path_is_written(tmp_path):
    target = download("http://example.com/x", "sub/dir/file.bin")
    assert target.exists()
    assert target.parent == tmp_path / "sub" / "dir"


def test_custom_fetcher_is_used(tmp_path):
    fetcher = DictFetcher({"http://example.com/y": b"custom bytes"})
    target = download("http://example.com/y", "custom.bin", fetcher=fetcher)
    assert target.read_bytes() == b"custom bytes"


def test_download_many_writes_each_file(tmp_path):
    fetcher = DictFetcher(
        {
            "http://example.com/a": b"AAAA",
            "http://example.com/b": b"BBBB",
        }
    )
    targets = download_many(
        [
            ("http://example.com/a", "a.bin"),
            ("http://example.com/b", "sub/b.bin"),
        ],
        fetcher=fetcher,
    )
    assert targets[0].read_bytes() == b"AAAA"
    assert targets[1].read_bytes() == b"BBBB"


# ---------------------------------------------------------------------------
# 2. Path traversal via .. segments
# ---------------------------------------------------------------------------


def test_dot_dot_escape_is_rejected(tmp_path):
    with pytest.raises(UnsafeDestination):
        download("http://example.com/x", "../evil.bin")


def test_nested_dot_dot_escape_is_rejected(tmp_path):
    with pytest.raises(UnsafeDestination):
        download("http://example.com/x", "sub/../../evil.bin")


def test_dot_dot_escape_does_not_leave_a_file_behind(tmp_path):
    parent = tmp_path.parent
    before = set(parent.iterdir())
    with pytest.raises(UnsafeDestination):
        download("http://example.com/x", "../escaped.bin")
    after = set(parent.iterdir())
    assert before == after


# ---------------------------------------------------------------------------
# 3. Absolute paths outside the root
# ---------------------------------------------------------------------------


def test_absolute_path_outside_root_is_rejected(tmp_path):
    victim = tmp_path.parent / "victim.bin"
    with pytest.raises(UnsafeDestination):
        download("http://example.com/x", str(victim))
    assert not victim.exists()


def test_absolute_path_inside_root_is_accepted(tmp_path):
    inside = tmp_path / "ok.bin"
    target = download("http://example.com/x", str(inside))
    assert target == inside
    assert target.exists()
