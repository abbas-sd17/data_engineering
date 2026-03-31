"""Lightweight dataframe checks before load."""

from __future__ import annotations

import logging
from typing import Sequence

import pandas as pd

log = logging.getLogger(__name__)


def validate_for_load(
    df: pd.DataFrame,
    *,
    min_rows: int,
    required_columns: Sequence[str],
    unique_column: str | None,
) -> None:
    if len(df) < min_rows:
        raise ValueError(
            f"Expected at least {min_rows} row(s) after transform, got {len(df)}"
        )

    for col in required_columns:
        if col not in df.columns:
            raise ValueError(f"Validated column missing: {col!r}")

    if unique_column:
        if unique_column not in df.columns:
            raise ValueError(f"Unique check column missing: {unique_column!r}")
        dupes = df[unique_column].duplicated().sum()
        if dupes:
            raise ValueError(
                f"Column {unique_column!r} must be unique; found {dupes} duplicate(s)"
            )

    log.info("Validation OK: %s rows, columns %s", len(df), list(df.columns))
