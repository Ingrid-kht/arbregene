from pathlib import Path

import duckdb
import pandas as pd

DB_PATH = Path("data/genealogy.duckdb")


def get_conn() -> duckdb.DuckDBPyConnection:
    return duckdb.connect(str(DB_PATH), read_only=True)


def df_to_records(df: pd.DataFrame) -> list[dict]:
    """Convert DataFrame to JSON-safe records (NaT→None, Timestamp→date/str)."""
    records = []
    for row in df.itertuples(index=False):
        d: dict = {}
        for col, val in zip(df.columns, row):
            if val is None:
                d[col] = None
            elif hasattr(val, "_value") and pd.isna(val):  # NaT
                d[col] = None
            elif isinstance(val, float) and pd.isna(val):
                d[col] = None
            elif isinstance(val, pd.Timestamp):
                d[col] = val.date() if val.tzinfo is None else val.date()
            else:
                d[col] = val
        records.append(d)
    return records
