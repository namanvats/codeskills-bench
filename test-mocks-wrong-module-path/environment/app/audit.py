"""Audit log for email delivery events."""

from typing import List


_LOG: List[dict] = []


def record_delivery(to: str, subject: str) -> None:
    _LOG.append({"to": to, "subject": subject})


def snapshot() -> List[dict]:
    return list(_LOG)


def reset() -> None:
    _LOG.clear()
