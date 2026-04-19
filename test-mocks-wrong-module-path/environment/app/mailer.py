"""Mailer stub used by the service.

The real implementation would contact an SMTP server; here the
function only records to the audit log and returns the address it
received.
"""

from app.audit import record_delivery


def deliver(to: str, subject: str, body: str) -> str:
    """Send ``body`` to ``to`` with ``subject`` and return the delivered address."""
    record_delivery(to, subject)
    return to
