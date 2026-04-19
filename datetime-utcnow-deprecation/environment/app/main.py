"""Integration entry point."""

from app.audit import record_event
from app.local_offset import hours_since_reference
from app.reports import current_report_window
from app.tokens import issue_token


def do_work(name: str) -> dict:
    event = record_event(name)
    token = issue_token("tok-abc", ttl_seconds=60)
    window = current_report_window()
    return {
        "event": event,
        "token": token,
        "window": window,
        "elapsed_hours": hours_since_reference(),
    }
