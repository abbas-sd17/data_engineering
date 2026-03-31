"""End-to-end orchestration: extract → transform → validate → load."""

from __future__ import annotations

import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Any

from src.config_loader import load_config, repo_root, resolve_path
from src.extract import fetch_json_list, persist_raw_json
from src.load import replace_sqlite_table, write_csv
from src.transform import rows_to_clean_dataframe
from src.validate import validate_for_load


def _setup_logging(config: dict[str, Any]) -> None:
    log_cfg = config.get("logging", {})
    if not isinstance(log_cfg, dict):
        raise ValueError("logging section must be a mapping")

    log_dir = repo_root() / str(log_cfg.get("log_dir", "logs"))
    log_file = str(log_cfg.get("log_file", "pipeline.log"))
    max_bytes = int(log_cfg.get("max_bytes", 1048576))
    backup_count = int(log_cfg.get("backup_count", 5))

    log_dir.mkdir(parents=True, exist_ok=True)
    log_path = log_dir / log_file

    root = logging.getLogger()
    root.setLevel(logging.INFO)
    fmt = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    fh = RotatingFileHandler(
        log_path,
        maxBytes=max_bytes,
        backupCount=backup_count,
        encoding="utf-8",
    )
    fh.setFormatter(fmt)
    fh.setLevel(logging.INFO)

    sh = logging.StreamHandler()
    sh.setFormatter(fmt)
    sh.setLevel(logging.INFO)

    root.handlers.clear()
    root.addHandler(fh)
    root.addHandler(sh)


def run_pipeline(config_path: Path | None = None) -> int:
    log = logging.getLogger("pipeline")
    try:
        config = load_config(config_path)

        _setup_logging(config)

        api = config.get("api", {})
        if not isinstance(api, dict):
            raise ValueError("api section must be a mapping")
        url = api.get("url")
        if not url or not isinstance(url, str):
            raise ValueError("api.url must be a non-empty string")
        timeout = float(api.get("timeout_seconds", 30))

        tf = config.get("transform", {})
        if not isinstance(tf, dict):
            raise ValueError("transform section must be a mapping")
        required = list(tf.get("required_columns", []))
        id_col = str(tf.get("id_column", "id"))
        derived = str(
            tf.get("derived_title_length_column", "title_len")
        )

        val_cfg = config.get("validation", {})
        if not isinstance(val_cfg, dict):
            raise ValueError("validation section must be a mapping")
        min_rows = int(val_cfg.get("min_rows", 1))
        unique_id = val_cfg.get("unique_id_column")
        unique_id_str = str(unique_id) if unique_id else None

        raw_path = resolve_path(config, "paths", "raw_json")
        csv_path = resolve_path(config, "paths", "processed_csv")
        db_path = resolve_path(config, "paths", "sqlite_db")

        sq = config.get("sqlite", {})
        if not isinstance(sq, dict):
            raise ValueError("sqlite section must be a mapping")
        table = str(sq.get("table_name", "posts"))

        log.info("Extracting from %s", url)
        rows = fetch_json_list(url, timeout)
        log.info("Fetched %s records", len(rows))
        persist_raw_json(rows, raw_path)
        log.info("Wrote raw JSON to %s", raw_path)

        df = rows_to_clean_dataframe(
            rows,
            required_columns=required,
            id_column=id_col,
            derived_title_length_column=derived,
        )
        log.info("Transformed to %s rows", len(df))

        validate_for_load(
            df,
            min_rows=min_rows,
            required_columns=required + [derived],
            unique_column=unique_id_str,
        )

        write_csv(df, csv_path)
        log.info("Wrote CSV to %s", csv_path)

        replace_sqlite_table(df, db_path, table)
        log.info("Loaded SQLite table %r at %s", table, db_path)

        log.info("Pipeline finished successfully")
        return 0

    except Exception:
        logging.getLogger("pipeline").exception("Pipeline failed")
        return 1


def main() -> None:
    sys.exit(run_pipeline())


if __name__ == "__main__":
    main()
