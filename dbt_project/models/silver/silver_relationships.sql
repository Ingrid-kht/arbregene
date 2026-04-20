{{ config(materialized="table") }}

SELECT
    id,
    person_id,
    relative_id,
    relationship_type,
    notes,
    CURRENT_TIMESTAMP AS loaded_at
FROM {{ source("bronze", "relationships") }}
