"""Pandas transforms: schema checks, null handling, dedupe, derived columns."""

from __future__ import annotations

import logging
from typing import Any, Sequence

import pandas as pd

log = logging.getLogger(__name__)


def rows_to_clean_dataframe(
    rows: list[dict[str, Any]],
    required_columns: Sequence[str],
    id_column: str,
    derived_title_length_column: str,
) -> pd.DataFrame:
    """
    Build a DataFrame, enforce required columns, drop nulls on keys,
    dedupe on `id_column`, add `derived_title_length_column` from `title`.
    """
    if not rows:
        log.warning("transform received zero rows")
        return pd.DataFrame(columns=list(required_columns) + [derived_title_length_column])

    df = pd.DataFrame(rows)

    missing = [c for c in required_columns if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}; got {list(df.columns)}")

    before = len(df)
    df = df.dropna(subset=list(required_columns))
    dropped_null = before - len(df)
    if dropped_null:
        log.info("Dropped %s rows with nulls in required columns", dropped_null)

    if id_column not in df.columns:
        raise ValueError(f"id column {id_column!r} not in frame")

    before_dedupe = len(df)
    df = df.drop_duplicates(subset=[id_column], keep="last")
    dupes = before_dedupe - len(df)
    if dupes:
        log.info("Removed %s duplicate rows on %s", dupes, id_column)

    if "title" not in df.columns:
        raise ValueError("Column 'title' required for derived length column")

    df = df.copy()
    df[derived_title_length_column] = df["title"].astype(str).str.len()

    return df
