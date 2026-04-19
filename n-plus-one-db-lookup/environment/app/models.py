"""Dataclasses modelling the tables queried by the report."""

from dataclasses import dataclass


@dataclass
class Order:
    id: int
    user_id: int
    total_cents: int


@dataclass
class User:
    id: int
    name: str
    address_id: int


@dataclass
class Address:
    id: int
    line1: str
    city: str


@dataclass
class ReportRow:
    order_id: int
    user_name: str
    city: str
    total_cents: int
