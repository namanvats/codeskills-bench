"""Integration entry point used by downstream callers."""

from typing import List

from app.fixtures import build_repository
from app.formatter import format_csv
from app.models import ReportRow
from app.report import OrderReport
from app.repository import OrderRepository


def run_report(repo: OrderRepository, order_ids: List[int]) -> List[ReportRow]:
    """Generate a report for the given order ids."""
    report = OrderReport(repo)
    return report.generate(order_ids)


def run_default_report(order_ids: List[int]) -> List[ReportRow]:
    """Spin up a fresh fixture repository and generate a report."""
    return run_report(build_repository(len(order_ids)), order_ids)
