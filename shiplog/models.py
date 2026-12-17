from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, field_validator

Kind = Literal["added", "changed", "fixed", "removed", "security"]


class ProjectIn(BaseModel):
    slug: str = Field(pattern=r"^[a-z0-9][a-z0-9-]{1,39}$")
    name: str = Field(min_length=1, max_length=80)


class Project(ProjectIn):
    id: int


class ReleaseIn(BaseModel):
    version: str = Field(pattern=r"^\d+\.\d+\.\d+$", examples=["1.4.0"])
    released_on: date

    @field_validator("released_on")
    @classmethod
    def not_in_future(cls, value: date) -> date:
        if value > date.today():
            raise ValueError("released_on cannot be in the future")
        return value


class EntryIn(BaseModel):
    kind: Kind
    text: str = Field(min_length=3, max_length=500)


class Entry(EntryIn):
    id: int


class Release(BaseModel):
    version: str
    released_on: date
    entries: list[Entry]


class Changelog(BaseModel):
    project: Project
    releases: list[Release]
