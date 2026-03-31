"""Load `config/config.yaml` and apply environment overrides."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any, cast

import yaml

_REPO_ROOT = Path(__file__).resolve().parent.parent


def repo_root() -> Path:
    return _REPO_ROOT


def load_config(path: Path | None = None) -> dict[str, Any]:
    cfg_path = path or _REPO_ROOT / "config" / "config.yaml"
    try:
        raw = yaml.safe_load(cfg_path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise RuntimeError(f"Cannot read config file {cfg_path}") from exc
    except yaml.YAMLError as exc:
        raise ValueError(f"Invalid YAML in {cfg_path}") from exc

    if not isinstance(raw, dict):
        raise ValueError("config root must be a mapping")
    data = cast(dict[str, Any], raw)

    env_url = os.environ.get("DATA_API_URL")
    if env_url:
        api = data.setdefault("api", {})
        if not isinstance(api, dict):
            raise ValueError("config.api must be a mapping when present")
        api["url"] = env_url

    return data


def resolve_path(config: dict[str, Any], *keys: str) -> Path:
    """Navigate nested keys (e.g. paths, processed_csv) and resolve under repo root."""
    cur: Any = config
    for k in keys:
        if not isinstance(cur, dict) or k not in cur:
            raise KeyError(".".join(keys))
        cur = cur[k]
    if not isinstance(cur, str):
        raise TypeError(f"config value at {'.'.join(keys)} must be a string path")
    p = Path(cur)
    if not p.is_absolute():
        p = _REPO_ROOT / p
    return p
