"""Remote data sync: a dashboard with no collector of its own (Streamlit Community Cloud) pulls the latest seed that the
GitHub Actions runner pushes to the `data` branch. Whichever side is fresher wins, so a machine running its own
`predix run` is never overwritten by older cloud data.
"""
from __future__ import annotations

import json
import logging
import os
from datetime import datetime, timezone
from pathlib import Path

import httpx
import pandas as pd

from . import seed
from .core import db
from .core.config import DATA_DIR, key, settings

log = logging.getLogger("predix.remote")
CACHE = DATA_DIR / "remote"


def url() -> str | None:
    if os.environ.get("PREDIX_REMOTE_DATA", "1") == "0":
        return None
    return os.environ.get("PREDIX_DATA_URL") or settings().get("remote_data", {}).get("url")


def _headers() -> dict:
    tok = key("GITHUB_TOKEN")
    return {"Authorization": f"token {tok}"} if tok else {}


def local_freshness() -> datetime | None:
    """Newest data the local DB holds (token snapshot or paper mark), used to decide whether remote is newer."""
    r = db.query("SELECT GREATEST(COALESCE((SELECT MAX(collected_at) FROM token_snapshots), TIMESTAMP '2000-01-01'),"
                 " COALESCE((SELECT MAX(ts) FROM paper_equity), TIMESTAMP '2000-01-01')) AS m").iloc[0]["m"]
    return None if pd.isna(r) or pd.Timestamp(r).year < 2001 else pd.Timestamp(r).tz_localize("UTC").to_pydatetime()


def sync(base: str | None = None, force: bool = False) -> dict:
    """Returns {"status": ..., ...}. Never raises: a dashboard must render with whatever it has."""
    base = base or url()
    if not base:
        return dict(status="disabled")
    try:
        with httpx.Client(timeout=30, headers=_headers(), follow_redirects=True) as c:
            r = c.get(f"{base}/manifest.json")
            if r.status_code == 404:
                return dict(status="no remote data yet (the collector workflow has not pushed a `data` branch)")
            r.raise_for_status()
            man = r.json()
            remote_at = datetime.fromisoformat(man["exported_at"])
            local_at = local_freshness()
            if not force and local_at is not None and local_at >= remote_at:
                return dict(status="local is newer or equal", local=local_at.isoformat(), remote=remote_at.isoformat())
            CACHE.mkdir(parents=True, exist_ok=True)
            for t in seed.TABLES:
                if t not in man.get("tables", {}):
                    continue
                rr = c.get(f"{base}/{t}.parquet")
                rr.raise_for_status()
                (CACHE / f"{t}.parquet").write_bytes(rr.content)
        (CACHE / "manifest.json").write_text(json.dumps(man))
        loaded = seed.load(CACHE, replace=True)
        log.info("remote sync: loaded %s", loaded)
        return dict(status="synced", remote=remote_at.isoformat(), tables=loaded)
    except Exception as e:
        log.warning("remote sync failed: %s", e)
        return dict(status=f"failed: {e}")
