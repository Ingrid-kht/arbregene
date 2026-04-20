import json
import logging
from pathlib import Path

from etl.models import PersonRaw, RelationshipRaw

logger = logging.getLogger(__name__)

RAW_DATA_PATH = Path("data/raw")


def extract_persons() -> list[PersonRaw]:
    path = RAW_DATA_PATH / "persons.json"
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    persons = [PersonRaw(**p) for p in data]
    logger.info("Extracted %d persons from %s", len(persons), path)
    return persons


def extract_relationships() -> list[RelationshipRaw]:
    path = RAW_DATA_PATH / "relationships.json"
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    rels = [RelationshipRaw(**r) for r in data]
    logger.info("Extracted %d relationships from %s", len(rels), path)
    return rels
