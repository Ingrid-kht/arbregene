FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Pipeline complet au build
RUN python -m etl.pipeline && \
    cd dbt_project && dbt run --profiles-dir . && dbt test --profiles-dir .

EXPOSE 8000 8501
