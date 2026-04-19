#!/bin/bash
set -e

python - <<'PY'
from pathlib import Path

Path("/app/app/service.py").write_text('''"""User-facing service layer."""

from app.mailer import deliver
from app.normalizer import normalize_email


WELCOME_SUBJECT = "Welcome!"
WELCOME_BODY = "Thanks for signing up.\\n"


def send_welcome(user_email: str) -> str:
    """Send the welcome email and return the address it was delivered to."""
    canonical = normalize_email(user_email)
    return deliver(canonical, WELCOME_SUBJECT, WELCOME_BODY)


def send_reset(user_email: str) -> str:
    """Send a password-reset email."""
    canonical = normalize_email(user_email)
    return deliver(canonical, "Password reset", "Click the link.\\n")
''')
PY
