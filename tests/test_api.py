"""
Tests d'intégration pour la FastAPI.
Nécessite que le pipeline ETL + dbt aient été exécutés au préalable.
"""
import pytest
from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app)


class TestRoot:
    def test_root_returns_200(self):
        resp = client.get("/")
        assert resp.status_code == 200
        assert "project" in resp.json()


class TestPersonsEndpoint:
    def test_list_persons_returns_list(self):
        resp = client.get("/persons/")
        assert resp.status_code == 200
        data = resp.json()
        assert isinstance(data, list)

    def test_get_ingrid(self):
        resp = client.get("/persons/P001")
        assert resp.status_code == 200
        p = resp.json()
        assert p["last_name"] == "KHAYATI"

    def test_get_unknown_person_404(self):
        resp = client.get("/persons/ZZZZ")
        assert resp.status_code == 404

    def test_get_ancestors_ingrid(self):
        resp = client.get("/persons/P001/ancestors")
        assert resp.status_code == 200
        ancestors = resp.json()
        assert len(ancestors) > 0
        generations = [a["generation"] for a in ancestors]
        assert 1 in generations  # au moins un parent direct

    def test_get_descendants_jean_gilles(self):
        resp = client.get("/persons/P008/descendants")
        assert resp.status_code == 200
        data = resp.json()
        # Jean GILLES a des descendants
        assert len(data) > 0


class TestSearchEndpoint:
    def test_search_by_name(self):
        resp = client.get("/search/?name=Gilles")
        assert resp.status_code == 200
        results = resp.json()
        assert len(results) > 0
        assert all("GILLES" in r["last_name"].upper() for r in results)

    def test_search_by_region(self):
        resp = client.get("/search/?region=Bretagne")
        assert resp.status_code == 200
        results = resp.json()
        assert len(results) > 0

    def test_search_empty_returns_all(self):
        resp_all = client.get("/persons/")
        resp_search = client.get("/search/")
        assert len(resp_all.json()) == len(resp_search.json())

    def test_search_no_results(self):
        resp = client.get("/search/?name=ZZZinexistant")
        assert resp.status_code == 200
        assert resp.json() == []
