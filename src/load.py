"""Write curated data to CSV and SQLite (full table replace per run)."""

from __future__ import annotations

import logging
import sqlite3
from pathlib import Path

import pandas as pd

log = logging.getLogger(__name__)


def write_csv(df: pd.DataFrame, path: Path) -> None:
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(path, index=False)
    except OSError as exc:
        log.exception("CSV write failed: %s", path)
        raise RuntimeError(f"Cannot write CSV to {path}") from exc


def replace_sqlite_table(df: pd.DataFrame, db_path: Path, table_name: str) -> None:
    """
    Replace `table_name` contents with `df` (batch ELT style full refresh).
    """
    try:
        db_path.parent.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        log.exception("Cannot create DB directory for %s", db_path)
        raise RuntimeError(f"Cannot prepare SQLite path {db_path}") from exc

    try:
        con = sqlite3.connect(db_path)
        try:
            df.to_sql(table_name, con, if_exists="replace", index=False)
            con.commit()
        finally:
            con.close()
    except (OSError, sqlite3.Error) as exc:
        log.exception("SQLite load failed: %s.%s", db_path, table_name)
        raise RuntimeError(f"Cannot load data into SQLite table {table_name}") from exc
