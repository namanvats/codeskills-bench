"""Async service wrappers over the in-memory store."""

import asyncio

from app.audit import record
from app.errors import ServiceError
from app.store import fetch_record


async def fetch_user(key: str) -> dict:
    await asyncio.sleep(0)
    record(f"fetch:{key}")
    value = fetch_record(key)
    if value is None:
        raise ServiceError(f"no record for {key!r}")
    return value


async def fetch_many(keys: list) -> list:
    await asyncio.sleep(0)
    record(f"fetch_many:{len(keys)}")
    results = []
    for key in keys:
        value = fetch_record(key)
        if value is not None:
            results.append(value)
    return results


async def ping() -> str:
    await asyncio.sleep(0)
    record("ping")
    return "pong"
