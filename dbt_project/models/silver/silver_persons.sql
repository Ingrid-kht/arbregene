{{ config(materialized="table") }}

SELECT
    id,
    first_name,
    UPPER(last_name)                                            AS last_name,
    TRIM(COALESCE(first_name || ' ', '') || UPPER(last_name))   AS full_name,
    TRY_CAST(birth_date AS DATE)                                AS birth_date,
    birth_place,
    birth_region,
    birth_country,
    gender,
    notes,
    -- Score de complétude : fraction de champs renseignés parmi les 6 champs biographiques
    ROUND(
        (
            (first_name   IS NOT NULL)::INTEGER +
            (birth_date   IS NOT NULL)::INTEGER +
            (birth_place  IS NOT NULL)::INTEGER +
            (birth_region IS NOT NULL)::INTEGER +
            (birth_country IS NOT NULL)::INTEGER +
            (gender       IS NOT NULL)::INTEGER
        ) / 6.0,
        4
    )                                                           AS data_completeness,
    CURRENT_TIMESTAMP                                           AS loaded_at
FROM {{ source("bronze", "persons") }}
