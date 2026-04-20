{{ config(materialized="table") }}

SELECT
    COALESCE(birth_region,  'Inconnue')  AS birth_region,
    COALESCE(birth_country, 'Inconnu')   AS birth_country,
    COUNT(*)                             AS person_count,
    COUNT(CASE WHEN gender = 'F' THEN 1 END) AS female_count,
    COUNT(CASE WHEN gender = 'M' THEN 1 END) AS male_count,
    ROUND(AVG(data_completeness) * 100, 1)   AS avg_completeness_pct
FROM {{ ref("silver_persons") }}
GROUP BY birth_region, birth_country
ORDER BY person_count DESC
