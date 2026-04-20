from typing import Optional

from fastapi import APIRouter

from api.database import df_to_records, get_conn
from api.schemas import PersonResponse

router = APIRouter()


@router.get("/", response_model=list[PersonResponse])
def search_persons(
    name: Optional[str] = None,
    region: Optional[str] = None,
    country: Optional[str] = None,
    gender: Optional[str] = None,
) -> list[dict]:
    """
    Recherche multi-critères dans l'arbre généalogique.
    Tous les filtres sont optionnels et combinables.
    """
    conditions: list[str] = ["1=1"]
    params: list[str] = []

    if name:
        conditions.append("LOWER(full_name) LIKE LOWER(?)")
        params.append(f"%{name}%")
    if region:
        conditions.append("LOWER(birth_region) LIKE LOWER(?)")
        params.append(f"%{region}%")
    if country:
        conditions.append("LOWER(birth_country) LIKE LOWER(?)")
        params.append(f"%{country}%")
    if gender:
        conditions.append("gender = ?")
        params.append(gender.upper())

    query = f"SELECT * FROM gold.gold_persons WHERE {' AND '.join(conditions)} ORDER BY last_name, first_name"

    conn = get_conn()
    try:
        df = conn.execute(query, params).fetchdf()
        return df_to_records(df)
    finally:
        conn.close()
