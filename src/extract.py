"""Fetch JSON array payloads from HTTP APIs."""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

import requests

log = logging.getLogger(__name__)


def fetch_json_list(url: str, timeout: float) -> list[dict[str, Any]]:
    """
    GET `url`, expect HTTP 2xx and a JSON body that decodes to a list of objects.
    """
    try:
        response = requests.get(url, timeout=timeout)
        response.raise_for_status()
    except requests.RequestException as exc:
        log.exception("HTTP request failed for %s", url)
        raise RuntimeError(f"Failed to fetch data from {url}") from exc

    try:
        payload = response.json()
    except json.JSONDecodeError as exc:
        log.exception("Response is not valid JSON")
        raise ValueError("API returned non-JSON body") from exc

    if not isinstance(payload, list):
        raise ValueError("Expected top-level JSON array from API")
    rows: list[dict[str, Any]] = []
    for i, item in enumerate(payload):
        if not isinstance(item, dict):
            raise ValueError(f"Row {i} is not a JSON object")
        rows.append(item)
    return rows


def persist_raw_json(rows: list[dict[str, Any]], path: Path) -> None:
    """Write raw records to disk (atomic replace via temp file)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    try:
        text = json.dumps(rows, ensure_ascii=False, indent=2)
        tmp.write_text(text, encoding="utf-8")
        tmp.replace(path)
    except OSError as exc:
        log.exception("Failed to write raw JSON to %s", path)
        if tmp.exists():
            tmp.unlink(missing_ok=True)
        raise RuntimeError(f"Cannot persist raw data to {path}") from exc
