#!/bin/bash
set -e

python - <<'PY'
from pathlib import Path

Path("/app/app/scheduler.py").write_text('''"""Scheduler time helpers."""

from datetime import datetime, timedelta

from app.models import Job, SessionToken


def time_to_next_run(job: Job) -> datetime:
    return datetime.now() + timedelta(minutes=job.interval_minutes)


def minutes_until(job: Job) -> int:
    delta = time_to_next_run(job) - datetime.now()
    return int(delta.total_seconds() // 60)


def token_expires_at(token: SessionToken) -> datetime:
    return token.issued_at + timedelta(seconds=token.ttl_seconds)


def is_token_expired(token: SessionToken) -> bool:
    return datetime.now() >= token_expires_at(token)
''')
PY
