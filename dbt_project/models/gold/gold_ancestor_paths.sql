{{ config(materialized="table") }}

-- CTE récursive : remonte toute la ligne d'ascendance pour chaque personne
WITH RECURSIVE ancestor_tree AS (
    -- Niveau 1 : parents directs
    SELECT
        person_id   AS root_id,
        relative_id AS ancestor_id,
        1           AS generation
    FROM {{ ref("silver_relationships") }}
    WHERE relationship_type = 'child_of'

    UNION ALL

    -- Niveaux suivants : parents des parents
    SELECT
        tree.root_id,
        rel.relative_id AS ancestor_id,
        tree.generation + 1
    FROM ancestor_tree tree
    JOIN {{ ref("silver_relationships") }} rel
        ON  tree.ancestor_id      = rel.person_id
        AND rel.relationship_type = 'child_of'
    WHERE tree.generation < 10
)

SELECT
    tree.root_id                                                   AS person_id,
    p1.full_name                                                   AS person_name,
    tree.ancestor_id,
    p2.full_name                                                   AS ancestor_name,
    p2.birth_region,
    p2.birth_country,
    tree.generation,
    CASE tree.generation
        WHEN 1 THEN 'Parent'
        WHEN 2 THEN 'Grand-parent'
        WHEN 3 THEN 'Arrière-grand-parent'
        WHEN 4 THEN 'Arrière-arrière-grand-parent'
        ELSE        'Ancêtre (Génération ' || tree.generation || ')'
    END                                                            AS degree_fr
FROM ancestor_tree tree
JOIN {{ ref("silver_persons") }} p1 ON tree.root_id     = p1.id
JOIN {{ ref("silver_persons") }} p2 ON tree.ancestor_id = p2.id
ORDER BY tree.root_id, tree.generation
