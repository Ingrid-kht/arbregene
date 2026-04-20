from fastapi import FastAPI

from api.routers import persons, search

app = FastAPI(
    title="Arbre Généalogique API",
    description="API de recherche généalogique — famille Gilles · Le Tulzo · Khayati",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.include_router(persons.router, prefix="/persons", tags=["Personnes"])
app.include_router(search.router, prefix="/search", tags=["Recherche"])


@app.get("/", tags=["Racine"])
def root() -> dict:
    return {
        "project": "Arbre Généalogique",
        "version": "1.0.0",
        "docs": "/docs",
    }


@app.get("/stats", tags=["Statistiques"])
def family_stats() -> list[dict]:
    from api.database import df_to_records, get_conn

    conn = get_conn()
    try:
        df = conn.execute("SELECT * FROM gold.gold_family_stats").fetchdf()
        return df_to_records(df)
    finally:
        conn.close()
