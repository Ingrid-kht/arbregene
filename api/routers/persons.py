from fastapi import APIRouter, HTTPException

from api.database import df_to_records, get_conn
from api.schemas import AncestorPathResponse, PersonResponse

router = APIRouter()


@router.get("/", response_model=list[PersonResponse])
def list_persons() -> list[dict]:
    conn = get_conn()
    try:
        df = conn.execute(
            "SELECT * FROM gold.gold_persons ORDER BY last_name, first_name"
        ).fetchdf()
        return df_to_records(df)
    finally:
        conn.close()


@router.get("/{person_id}", response_model=PersonResponse)
def get_person(person_id: str) -> dict:
    conn = get_conn()
    try:
        df = conn.execute(
            "SELECT * FROM gold.gold_persons WHERE id = ?", [person_id]
        ).fetchdf()
    finally:
        conn.close()

    if df.empty:
        raise HTTPException(status_code=404, detail=f"Personne '{person_id}' introuvable")
    return df_to_records(df)[0]


@router.get("/{person_id}/ancestors", response_model=list[AncestorPathResponse])
def get_ancestors(person_id: str) -> list[dict]:
    conn = get_conn()
    try:
        df = conn.execute(
            "SELECT * FROM gold.gold_ancestor_paths WHERE person_id = ? ORDER BY generation",
            [person_id],
        ).fetchdf()
        return df_to_records(df)
    finally:
        conn.close()


@router.get("/{person_id}/descendants", response_model=list[AncestorPathResponse])
def get_descendants(person_id: str) -> list[dict]:
    """Retourne toutes les personnes dont person_id est un ancêtre."""
    conn = get_conn()
    try:
        df = conn.execute(
            "SELECT * FROM gold.gold_ancestor_paths WHERE ancestor_id = ? ORDER BY generation",
            [person_id],
        ).fetchdf()
        return df_to_records(df)
    finally:
        conn.close()
