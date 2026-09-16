"""Thin HTTP layer: retries, timeouts, and a health record for every call.

Every connector goes through `get_json` so the dashboard's Data Health page reflects reality.
"""
from __future__ import annotations

import time
from datetime import datetime, timezone

import httpx
import pandas as pd
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from . import db

UA = "predix-research/0.1 (advisory research tool)"
_TIMEOUT = httpx.Timeout(20.0, connect=10.0)


class SourceError(Exception):
    pass


def _record(source: str, ok: bool, status: int | None, latency_ms: float, error: str | None) -> None:
    try:
        db.insert_df(
            "source_health",
            pd.DataFrame(
                [dict(source=source, checked_at=datetime.now(timezone.utc), ok=ok,
                      status_code=status, latency_ms=latency_ms, error=error)]
            ),
        )
    except Exception:
        pass  # health logging must never break a fetch


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=8),
       retry=retry_if_exception_type(httpx.TransportError), reraise=True)
def _get(url: str, params: dict | None, headers: dict | None) -> httpx.Response:
    with httpx.Client(timeout=_TIMEOUT, headers={"User-Agent": UA, **(headers or {})}) as c:
        return c.get(url, params=params)


def get_json(source: str, url: str, params: dict | None = None, headers: dict | None = None):
    t0 = time.perf_counter()
    try:
        r = _get(url, params, headers)
        ms = (time.perf_counter() - t0) * 1000
        if r.status_code >= 400:
            _record(source, False, r.status_code, ms, r.text[:200])
            raise SourceError(f"{source}: HTTP {r.status_code}")
        _record(source, True, r.status_code, ms, None)
        return r.json()
    except httpx.HTTPError as e:
        _record(source, False, None, (time.perf_counter() - t0) * 1000, str(e)[:200])
        raise SourceError(f"{source}: {e}") from e
