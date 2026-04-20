import logging
import sys

from etl.extract import extract_persons, extract_relationships
from etl.load import get_connection, load_bronze
from etl.transform import transform_persons

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)


def run() -> None:
    logger.info("=== ETL Pipeline — Arbre Généalogique ===")

    # Extract
    persons_raw = extract_persons()
    rels_raw = extract_relationships()

    # Transform (Pydantic validation + cleaning)
    persons_clean = transform_persons(persons_raw)

    # Load bronze (raw, unmodified)
    conn = get_connection()
    try:
        load_bronze(
            conn,
            persons_raw=[p.model_dump() for p in persons_raw],
            rels_raw=[r.model_dump() for r in rels_raw],
        )
    finally:
        conn.close()

    logger.info("=== ETL terminé ✓ ===")
    logger.info("Base : data/genealogy.duckdb")
    logger.info("Étape suivante : cd dbt_project && dbt run --profiles-dir .")


if __name__ == "__main__":
    run()
