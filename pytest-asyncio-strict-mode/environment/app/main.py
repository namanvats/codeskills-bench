"""Sync entry point for environments that cannot run the async API directly."""

import asyncio

from app.service import fetch_user, ping


def run_ping() -> str:
    return asyncio.run(ping())


def run_fetch_user(key: str) -> dict:
    return asyncio.run(fetch_user(key))
