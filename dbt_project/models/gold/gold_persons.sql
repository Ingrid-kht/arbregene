{{ config(materialized="table") }}

WITH parent_counts AS (
    SELECT person_id, COUNT(*) AS cnt
    FROM {{ ref("silver_relationships") }}
    WHERE relationship_type = 'child_of'
    GROUP BY person_id
),

children_counts AS (
    SELECT relative_id AS person_id, COUNT(*) AS cnt
    FROM {{ ref("silver_relationships") }}
    WHERE relationship_type = 'child_of'
    GROUP BY relative_id
),

-- Frères/sœurs : personnes qui partagent au moins un parent
sibling_counts AS (
    SELECT r1.person_id, COUNT(DISTINCT r2.person_id) - 1 AS cnt
    FROM {{ ref("silver_relationships") }} r1
    JOIN {{ ref("silver_relationships") }} r2
        ON  r1.relative_id        = r2.relative_id
        AND r1.relationship_type  = 'child_of'
        AND r2.relationship_type  = 'child_of'
        AND r1.person_id         != r2.person_id
    GROUP BY r1.person_id
)

SELECT
    p.*,
    COALESCE(pc.cnt, 0)  AS parent_count,
    COALESCE(cc.cnt, 0)  AS children_count,
    COALESCE(sc.cnt, 0)  AS sibling_count
FROM {{ ref("silver_persons") }} p
LEFT JOIN parent_counts   pc ON p.id = pc.person_id
LEFT JOIN children_counts cc ON p.id = cc.person_id
LEFT JOIN sibling_counts  sc ON p.id = sc.person_id
