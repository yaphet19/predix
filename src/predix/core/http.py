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

# Per-source calls-per-minute ceilings, kept under each free tier's published limit.
RATE_LIMITS = {"geckoterminal": 12, "dexscreener": 250, "goplus": 25, "rugcheck": 25, "honeypot_is": 40, "coinbase": 8 * 60, "okx": 15 * 60, "coingecko": 25, "helius": 300}


class _Bucket:
    """Simple token bucket: `rate` calls per minute, thread-safe."""

    def __init__(self, rate: int):
        import threading
        self.rate, self.tokens, self.last, self.lock = rate, float(rate) / 3, time.monotonic(), threading.Lock()

    def take(self) -> None:
        while True:
            with self.lock:
                now = time.monotonic()
                self.tokens = min(self.rate, self.tokens + (now - self.last) * self.rate / 60)
                self.last = now
                if self.tokens >= 1:
                    self.tokens -= 1
                    return
                wait = (1 - self.tokens) * 60 / self.rate
            time.sleep(wait)


_BUCKETS: dict[str, _Bucket] = {}


def throttle(source: str) -> None:
    if source in RATE_LIMITS:
        _BUCKETS.setdefault(source, _Bucket(RATE_LIMITS[source])).take()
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
    throttle(source)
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


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=8),
       retry=retry_if_exception_type(httpx.TransportError), reraise=True)
def _post(url: str, body, headers: dict | None) -> httpx.Response:
    with httpx.Client(timeout=_TIMEOUT, headers={"User-Agent": UA, **(headers or {})}) as c:
        return c.post(url, json=body)


def post_json(source: str, url: str, body, headers: dict | None = None):
    """JSON POST with the same throttling, retries and health logging as get_json."""
    throttle(source)
    t0 = time.perf_counter()
    try:
        r = _post(url, body, headers)
        ms = (time.perf_counter() - t0) * 1000
        if r.status_code >= 400:
            _record(source, False, r.status_code, ms, r.text[:200])
            raise SourceError(f"{source}: HTTP {r.status_code}")
        _record(source, True, r.status_code, ms, None)
        return r.json()
    except httpx.HTTPError as e:
        _record(source, False, None, (time.perf_counter() - t0) * 1000, str(e)[:200])
        raise SourceError(f"{source}: {e}") from e
