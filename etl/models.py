from __future__ import annotations

from datetime import date
from enum import Enum
from typing import Optional

from pydantic import BaseModel, field_validator, model_validator


class Gender(str, Enum):
    M = "M"
    F = "F"


class RelationshipType(str, Enum):
    child_of = "child_of"
    married_to = "married_to"


class PersonRaw(BaseModel):
    id: str
    first_name: Optional[str]
    last_name: str
    birth_date: Optional[str]
    birth_place: Optional[str]
    birth_region: Optional[str]
    birth_country: Optional[str]
    gender: Optional[Gender]
    notes: Optional[str]

    @field_validator("last_name")
    @classmethod
    def last_name_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("last_name cannot be empty")
        return v


class PersonClean(BaseModel):
    id: str
    first_name: Optional[str]
    last_name: str
    full_name: str
    birth_date: Optional[date]
    birth_place: Optional[str]
    birth_region: Optional[str]
    birth_country: Optional[str]
    gender: Optional[Gender]
    notes: Optional[str]
    data_completeness: float


class RelationshipRaw(BaseModel):
    id: str
    person_id: str
    relative_id: str
    relationship_type: RelationshipType
    notes: Optional[str]

    @model_validator(mode="after")
    def no_self_reference(self) -> RelationshipRaw:
        if self.person_id == self.relative_id:
            raise ValueError(f"person_id and relative_id cannot be equal: {self.person_id}")
        return self
