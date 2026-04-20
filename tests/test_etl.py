import pytest

from etl.extract import extract_persons, extract_relationships
from etl.models import PersonRaw, RelationshipRaw
from etl.transform import calculate_completeness, transform_person, transform_persons


class TestExtract:
    def test_extract_persons_returns_list(self):
        persons = extract_persons()
        assert isinstance(persons, list)
        assert len(persons) > 0

    def test_extract_persons_are_valid_models(self):
        persons = extract_persons()
        assert all(isinstance(p, PersonRaw) for p in persons)

    def test_ingrid_present(self):
        persons = extract_persons()
        ingrid = next((p for p in persons if p.id == "P001"), None)
        assert ingrid is not None
        assert ingrid.first_name == "Ingrid"
        assert ingrid.last_name == "KHAYATI"
        assert ingrid.birth_date == "2000-12-02"
        assert ingrid.birth_place == "Nantes"

    def test_extract_relationships_returns_list(self):
        rels = extract_relationships()
        assert isinstance(rels, list)
        assert len(rels) > 0

    def test_no_self_referencing_relationship(self):
        rels = extract_relationships()
        for r in rels:
            assert r.person_id != r.relative_id


class TestTransform:
    def _make_raw(self, **kwargs) -> PersonRaw:
        defaults = dict(
            id="TEST",
            first_name="Jean",
            last_name="DUPONT",
            birth_date="1980-06-15",
            birth_place="Paris",
            birth_region="Île-de-France",
            birth_country="France",
            gender="M",
            notes=None,
        )
        defaults.update(kwargs)
        return PersonRaw(**defaults)

    def test_completeness_full(self):
        raw = self._make_raw()
        assert calculate_completeness(raw) == 1.0

    def test_completeness_partial(self):
        raw = self._make_raw(first_name=None, birth_date=None, birth_place=None)
        score = calculate_completeness(raw)
        assert 0 < score < 1.0

    def test_completeness_minimal(self):
        raw = self._make_raw(
            first_name=None, birth_date=None, birth_place=None,
            birth_region=None, birth_country=None, gender=None
        )
        assert calculate_completeness(raw) == 0.0

    def test_transform_full_name(self):
        raw = self._make_raw(first_name="Françoise", last_name="GILLES")
        clean = transform_person(raw)
        assert clean.full_name == "Françoise GILLES"

    def test_transform_no_first_name(self):
        raw = self._make_raw(first_name=None, last_name="KHAYATI")
        clean = transform_person(raw)
        assert clean.full_name == "KHAYATI"

    def test_transform_birth_date_parsed(self):
        from datetime import date
        raw = self._make_raw(birth_date="2000-12-02")
        clean = transform_person(raw)
        assert clean.birth_date == date(2000, 12, 2)

    def test_transform_persons_bulk(self):
        raws = extract_persons()
        cleaned = transform_persons(raws)
        assert len(cleaned) == len(raws)
        assert all(c.full_name for c in cleaned)


class TestModels:
    def test_person_raw_empty_last_name_raises(self):
        with pytest.raises(Exception):
            PersonRaw(id="X", last_name="", first_name=None, birth_date=None,
                      birth_place=None, birth_region=None, birth_country=None,
                      gender=None, notes=None)

    def test_relationship_self_reference_raises(self):
        with pytest.raises(Exception):
            RelationshipRaw(id="R999", person_id="P001", relative_id="P001",
                            relationship_type="child_of", notes=None)
