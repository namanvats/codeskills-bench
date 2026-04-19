"""Format a :class:`ReportRow` into string shapes used by various sinks.

The formatter is purely output-side; it does not issue repository
lookups. If the report generator passes a well-formed row the
formatter will faithfully render it.
"""

from typing import List

from app.models import ReportRow


def format_row_csv(row: ReportRow) -> str:
    return f"{row.order_id},{row.user_name},{row.city},{row.total_cents}"


def format_csv(rows: List[ReportRow]) -> str:
    header = "order_id,user_name,city,total_cents"
    body = "\n".join(format_row_csv(row) for row in rows)
    if not body:
        return header
    return header + "\n" + body


def format_dicts(rows: List[ReportRow]) -> List[dict]:
    return [
        {
            "order_id": row.order_id,
            "user_name": row.user_name,
            "city": row.city,
            "total_cents": row.total_cents,
        }
        for row in rows
    ]
