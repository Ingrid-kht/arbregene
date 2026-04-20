from datetime import date
from typing import Optional

from pydantic import BaseModel


class PersonResponse(BaseModel):
    id: str
    first_name: Optional[str]
    last_name: str
    full_name: str
    birth_date: Optional[date]
    birth_place: Optional[str]
    birth_region: Optional[str]
    birth_country: Optional[str]
    gender: Optional[str]
    notes: Optional[str]
    data_completeness: float
    parent_count: int
    children_count: int
    sibling_count: int


class AncestorPathResponse(BaseModel):
    person_id: str
    person_name: str
    ancestor_id: str
    ancestor_name: str
    birth_region: Optional[str]
    birth_country: Optional[str]
    generation: int
    degree_fr: str


class FamilyStatResponse(BaseModel):
    birth_region: str
    birth_country: str
    person_count: int
    female_count: int
    male_count: int
    avg_completeness_pct: float
