from pathlib import Path

import duckdb
import pandas as pd
import streamlit as st

DB_PATH = Path("data/genealogy.duckdb")

st.set_page_config(
    page_title="Arbre Généalogique",
    page_icon="🌳",
    layout="wide",
)


@st.cache_resource
def get_conn() -> duckdb.DuckDBPyConnection:
    return duckdb.connect(str(DB_PATH), read_only=True)


conn = get_conn()

st.title("🌳 Arbre Généalogique — Famille Gilles · Le Tulzo · Khayati")
st.caption("Architecture Medallion (Bronze → Silver → Gold) · DuckDB · dbt · FastAPI")
st.divider()

tab1, tab2, tab3, tab4 = st.tabs(
    ["👥 Toutes les personnes", "🔍 Recherche", "🌿 Ancêtres & Descendants", "📊 Statistiques"]
)

# ── Tab 1 : liste complète ──────────────────────────────────────────────────
with tab1:
    df = conn.execute(
        """
        SELECT id, full_name, birth_date, birth_place, birth_region,
               birth_country, gender, parent_count, children_count,
               sibling_count, ROUND(data_completeness * 100, 0) AS completeness_pct
        FROM gold.gold_persons
        ORDER BY last_name, first_name
        """
    ).fetchdf()

    st.subheader(f"{len(df)} personnes dans la base")
    st.dataframe(df, use_container_width=True, hide_index=True)

# ── Tab 2 : recherche multi-critères ───────────────────────────────────────
with tab2:
    st.subheader("Recherche multi-critères")
    col1, col2, col3 = st.columns(3)

    with col1:
        name_q = st.text_input("Nom / Prénom", placeholder="ex : Gilles")
        region_q = st.text_input("Région de naissance", placeholder="ex : Bretagne")
    with col2:
        country_q = st.text_input("Pays", placeholder="ex : France")
        gender_q = st.selectbox("Genre", ["Tous", "F", "M"])
    with col3:
        st.write("")
        st.write("")
        search_btn = st.button("🔍 Rechercher", use_container_width=True)

    conditions = ["1=1"]
    params: list = []
    if name_q:
        conditions.append("LOWER(full_name) LIKE LOWER(?)")
        params.append(f"%{name_q}%")
    if region_q:
        conditions.append("LOWER(birth_region) LIKE LOWER(?)")
        params.append(f"%{region_q}%")
    if country_q:
        conditions.append("LOWER(birth_country) LIKE LOWER(?)")
        params.append(f"%{country_q}%")
    if gender_q != "Tous":
        conditions.append("gender = ?")
        params.append(gender_q)

    results = conn.execute(
        f"SELECT * FROM gold.gold_persons WHERE {' AND '.join(conditions)} ORDER BY last_name",
        params,
    ).fetchdf()

    st.info(f"{len(results)} résultat(s)")
    st.dataframe(results, use_container_width=True, hide_index=True)

# ── Tab 3 : ancêtres & descendants ─────────────────────────────────────────
with tab3:
    st.subheader("Explorer les liens de parenté")
    persons_df = conn.execute(
        "SELECT id, full_name FROM silver.silver_persons ORDER BY last_name, first_name"
    ).fetchdf()

    selected_id = st.selectbox(
        "Choisir une personne",
        options=persons_df["id"].tolist(),
        format_func=lambda x: persons_df.loc[persons_df["id"] == x, "full_name"].values[0],
    )

    col_a, col_d = st.columns(2)

    with col_a:
        st.markdown("#### 🔼 Ancêtres")
        ancestors = conn.execute(
            """
            SELECT degree_fr AS degré, ancestor_name AS ancêtre,
                   birth_region AS région, birth_country AS pays, generation
            FROM gold.gold_ancestor_paths
            WHERE person_id = ?
            ORDER BY generation
            """,
            [selected_id],
        ).fetchdf()
        if ancestors.empty:
            st.info("Aucun ancêtre enregistré.")
        else:
            st.dataframe(ancestors, use_container_width=True, hide_index=True)

    with col_d:
        st.markdown("#### 🔽 Descendants")
        descendants = conn.execute(
            """
            SELECT degree_fr AS degré, person_name AS descendant,
                   generation
            FROM gold.gold_ancestor_paths
            WHERE ancestor_id = ?
            ORDER BY generation
            """,
            [selected_id],
        ).fetchdf()
        if descendants.empty:
            st.info("Aucun descendant enregistré.")
        else:
            st.dataframe(descendants, use_container_width=True, hide_index=True)

    # Arbre textuel simple
    if selected_id and not ancestors.empty:
        st.markdown("#### 🌳 Arbre d'ascendance")
        for _, row in ancestors.iterrows():
            indent = "  " * int(row["generation"])
            st.markdown(f"{indent}↳ **{row['ancêtre']}** — {row['degré']}")

# ── Tab 4 : statistiques ───────────────────────────────────────────────────
with tab4:
    st.subheader("Statistiques de la famille")

    total = conn.execute("SELECT COUNT(*) FROM silver.silver_persons").fetchone()[0]
    bretagne = conn.execute(
        "SELECT COUNT(*) FROM silver.silver_persons WHERE birth_region = 'Bretagne'"
    ).fetchone()[0]
    avg_comp = conn.execute(
        "SELECT ROUND(AVG(data_completeness)*100, 1) FROM silver.silver_persons"
    ).fetchone()[0]

    c1, c2, c3 = st.columns(3)
    c1.metric("Personnes total", total)
    c2.metric("Racines bretonnes", bretagne, f"{round(bretagne/total*100)}%")
    c3.metric("Complétude moyenne", f"{avg_comp}%")

    st.divider()

    stats = conn.execute("SELECT * FROM gold.gold_family_stats").fetchdf()
    st.subheader("Répartition par région / pays")
    st.dataframe(stats, use_container_width=True, hide_index=True)

    # Graphique
    chart_data = stats.set_index("birth_region")[["person_count"]].rename(
        columns={"person_count": "Personnes"}
    )
    st.bar_chart(chart_data)
