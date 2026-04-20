import logging
from datetime import date

from etl.models import PersonClean, PersonRaw

logger = logging.getLogger(__name__)

_COMPLETENESS_FIELDS = (
    "first_name",
    "birth_date",
    "birth_place",
    "birth_region",
    "birth_country",
    "gender",
)


def calculate_completeness(person: PersonRaw) -> float:
    filled = sum(1 for field in _COMPLETENESS_FIELDS if getattr(person, field) is not None)
    return round(filled / len(_COMPLETENESS_FIELDS), 4)


def transform_person(raw: PersonRaw) -> PersonClean:
    birth_date: date | None = None
    if raw.birth_date:
        birth_date = date.fromisoformat(raw.birth_date)

    first = raw.first_name or ""
    full_name = f"{first} {raw.last_name}".strip()

    return PersonClean(
        id=raw.id,
        first_name=raw.first_name,
        last_name=raw.last_name,
        full_name=full_name,
        birth_date=birth_date,
        birth_place=raw.birth_place,
        birth_region=raw.birth_region,
        birth_country=raw.birth_country,
        gender=raw.gender,
        notes=raw.notes,
        data_completeness=calculate_completeness(raw),
    )


def transform_persons(raws: list[PersonRaw]) -> list[PersonClean]:
    cleaned = [transform_person(r) for r in raws]
    avg = sum(p.data_completeness for p in cleaned) / len(cleaned) if cleaned else 0
    logger.info("Transformed %d persons — avg completeness: %.0f%%", len(cleaned), avg * 100)
    return cleaned
