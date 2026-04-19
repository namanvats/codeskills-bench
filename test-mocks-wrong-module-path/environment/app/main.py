"""Integration entry point."""

from app.service import send_reset, send_welcome


def run_signup_flow(raw_email: str) -> str:
    return send_welcome(raw_email)
