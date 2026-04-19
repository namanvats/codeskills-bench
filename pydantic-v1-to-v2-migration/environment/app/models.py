"""Pydantic models used across the application.

These models were originally written for Pydantic v1 and are being
migrated to v2. They still use the ``@validator`` decorator (which
Pydantic v2 still accepts, with a deprecation warning) — that part
does not need to change.

See :mod:`app.settings` for the piece of the migration that is still
broken.
"""

from typing import List, Optional

from pydantic import BaseModel, Field, validator


class Address(BaseModel):
    line1: str
    city: str
    postal_code: str


class User(BaseModel):
    id: int
    name: str
    email: str
    tags: List[str] = Field(default_factory=list)
    address: Optional[Address] = None

    @validator("email")
    def _email_must_have_at(cls, value: str) -> str:
        if "@" not in value:
            raise ValueError("email must contain an @")
        return value.strip().lower()

    @validator("tags", each_item=True)
    def _tag_must_be_lowercase(cls, value: str) -> str:
        if not value:
            raise ValueError("tag must not be empty")
        return value.lower()


class Team(BaseModel):
    name: str
    members: List[User] = Field(default_factory=list)

    @validator("name")
    def _name_not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("team name must not be blank")
        return value
