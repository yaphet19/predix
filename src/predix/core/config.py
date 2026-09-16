"""Load config/settings.yaml and .env. Keys never live in YAML."""
from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

import yaml
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[3]
CONFIG_PATH = ROOT / "config" / "settings.yaml"
DATA_DIR = ROOT / "data"


@lru_cache(maxsize=1)
def settings() -> dict:
    load_dotenv(ROOT / ".env")
    with open(CONFIG_PATH) as f:
        return yaml.safe_load(f)


def key(name: str) -> str | None:
    """Return an API key from the environment, or None (free tiers work without most keys)."""
    load_dotenv(ROOT / ".env")
    v = os.environ.get(name, "").strip()
    return v or None
