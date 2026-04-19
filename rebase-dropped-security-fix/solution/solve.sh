#!/bin/bash
set -e

python - <<'PY'
from pathlib import Path

path = Path("/app/app/downloader.py")
text = path.read_text()

old_imports = """from app.config import ensure_downloads_root
from app.fetcher import ContentFetcher, StaticFetcher"""
new_imports = """from app.config import ensure_downloads_root
from app.fetcher import ContentFetcher, StaticFetcher
from app.paths import ensure_safe_dest"""

old_body = """    root = ensure_downloads_root()
    fetcher = fetcher or StaticFetcher()
    payload = fetcher.fetch(url)

    candidate = Path(dest)"""
new_body = """    root = ensure_downloads_root()
    ensure_safe_dest(dest)
    fetcher = fetcher or StaticFetcher()
    payload = fetcher.fetch(url)

    candidate = Path(dest)"""

if old_imports not in text:
    raise SystemExit("Expected import block not found")
if old_body not in text:
    raise SystemExit("Expected body block not found")

text = text.replace(old_imports, new_imports)
text = text.replace(old_body, new_body)
path.write_text(text)
PY
