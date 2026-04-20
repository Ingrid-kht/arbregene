.PHONY: install etl dbt-run dbt-test dbt-docs api dashboard test all

install:
	pip install -r requirements.txt

etl:
	python -m etl.pipeline

dbt-run:
	cd dbt_project && dbt run --profiles-dir .

dbt-test:
	cd dbt_project && dbt test --profiles-dir .

dbt-docs:
	cd dbt_project && dbt docs generate --profiles-dir . && dbt docs serve --profiles-dir .

api:
	uvicorn api.main:app --reload --host 0.0.0.0 --port 8000

dashboard:
	streamlit run dashboard/app.py --server.port 8501

test:
	pytest tests/ -v

# Pipeline complet : ETL → dbt silver/gold → tests
all: etl dbt-run dbt-test test
