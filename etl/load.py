import logging
from pathlib import Path

import duckdb
import pandas as pd

from etl.models import RelationshipRaw

logger = logging.getLogger(__name__)

DB_PATH = Path("data/genealogy.duckdb")


def get_connection() -> duckdb.DuckDBPyConnection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return duckdb.connect(str(DB_PATH))


def load_bronze(
    conn: duckdb.DuckDBPyConnection,
    persons_raw: list[dict],
    rels_raw: list[dict],
) -> None:
    conn.execute("CREATE SCHEMA IF NOT EXISTS bronze")

    df_persons = pd.DataFrame(persons_raw)
    conn.execute("CREATE OR REPLACE TABLE bronze.persons AS SELECT * FROM df_persons")

    df_rels = pd.DataFrame(rels_raw)
    conn.execute("CREATE OR REPLACE TABLE bronze.relationships AS SELECT * FROM df_rels")

    n_p = conn.execute("SELECT COUNT(*) FROM bronze.persons").fetchone()[0]
    n_r = conn.execute("SELECT COUNT(*) FROM bronze.relationships").fetchone()[0]
    logger.info("Bronze loaded — %d persons, %d relationships", n_p, n_r)
