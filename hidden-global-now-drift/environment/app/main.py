"""Integration entry point."""

from app.models import Job
from app.scheduler import minutes_until, time_to_next_run
from app.tokens import issue_token


def describe_next_run(job_id: int, name: str, interval: int) -> str:
    job = Job(id=job_id, name=name, interval_minutes=interval)
    return f"{name}@{time_to_next_run(job).isoformat()}"
