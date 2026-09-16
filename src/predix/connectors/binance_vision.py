"""Historical majors data from Binance's public static archive (data.binance.vision).

These are plain zip files, not the geo-blocked API. Used for backfill only.
Kline timestamps switched to microseconds in 2025+ files; we normalize on magnitude.
"""
from __future__ import annotations

import io
import zipfile
from datetime import datetime, timezone

import httpx
import pandas as pd

BASE = "https://data.binance.vision/data"
KLINE_COLS = ["open_time", "open", "high", "low", "close", "volume", "close_time", "quote_vol", "trades", "tb_base", "tb_quote", "ignore"]


def _ts(series: pd.Series) -> pd.Series:
    s = series.astype("int64")
    unit = "us" if s.iloc[0] > 1e14 else "ms"
    return pd.to_datetime(s, unit=unit, utc=True)


def _zip_csv(url: str, names: list[str] | None) -> pd.DataFrame | None:
    r = httpx.get(url, timeout=60, follow_redirects=True)
    if r.status_code == 404:
        return None
    r.raise_for_status()
    with zipfile.ZipFile(io.BytesIO(r.content)) as z:
        with z.open(z.namelist()[0]) as f:
            head = f.read(64).decode(errors="ignore")
        with z.open(z.namelist()[0]) as f:
            has_header = not head[:1].isdigit()
            return pd.read_csv(f, header=0 if has_header else None, names=None if has_header else names)


def month_range(start: str, end: str | None = None) -> list[str]:
    end = end or datetime.now(timezone.utc).strftime("%Y-%m")
    return [p.strftime("%Y-%m") for p in pd.period_range(start, end, freq="M")]


def spot_klines_month(symbol: str, ym: str, interval: str = "1h") -> pd.DataFrame | None:
    df = _zip_csv(f"{BASE}/spot/monthly/klines/{symbol}USDT/{interval}/{symbol}USDT-{interval}-{ym}.zip", KLINE_COLS)
    if df is None or df.empty:
        return None
    out = pd.DataFrame({"symbol": symbol, "ts": _ts(df["open_time"]), "open": df["open"].astype(float), "high": df["high"].astype(float),
                        "low": df["low"].astype(float), "close": df["close"].astype(float), "volume": df["volume"].astype(float),
                        "source": "binance_vision", "collected_at": datetime.now(timezone.utc)})
    return out


def funding_month(symbol: str, ym: str) -> pd.DataFrame | None:
    df = _zip_csv(f"{BASE}/futures/um/monthly/fundingRate/{symbol}USDT/{symbol}USDT-fundingRate-{ym}.zip", None)
    if df is None or df.empty:
        return None
    df.columns = [c.strip() for c in df.columns]
    return pd.DataFrame({"symbol": symbol, "ts": _ts(df["calc_time"]), "funding_rate": df["last_funding_rate"].astype(float),
                         "source": "binance_vision", "collected_at": datetime.now(timezone.utc)})


def metrics_day(symbol: str, day: str) -> pd.DataFrame | None:
    """Daily 5-minute metrics: open interest, long/short ratios, taker ratio. Only daily files exist."""
    df = _zip_csv(f"{BASE}/futures/um/daily/metrics/{symbol}USDT/{symbol}USDT-metrics-{day}.zip", None)
    if df is None or df.empty:
        return None
    df.columns = [c.strip() for c in df.columns]
    return pd.DataFrame({"symbol": symbol, "ts": pd.to_datetime(df["create_time"], utc=True),
                         "open_interest": df["sum_open_interest"].astype(float), "oi_value": df["sum_open_interest_value"].astype(float),
                         "long_short_ratio": df["count_long_short_ratio"].astype(float),
                         "top_trader_ls_ratio": df["sum_toptrader_long_short_ratio"].astype(float),
                         "taker_buy_sell_ratio": df["sum_taker_long_short_vol_ratio"].astype(float),
                         "source": "binance_vision", "collected_at": datetime.now(timezone.utc)})


def spot_klines_day(symbol: str, day: str, interval: str = "1h") -> pd.DataFrame | None:
    df = _zip_csv(f"{BASE}/spot/daily/klines/{symbol}USDT/{interval}/{symbol}USDT-{interval}-{day}.zip", KLINE_COLS)
    if df is None or df.empty:
        return None
    return pd.DataFrame({"symbol": symbol, "ts": _ts(df["open_time"]), "open": df["open"].astype(float), "high": df["high"].astype(float),
                         "low": df["low"].astype(float), "close": df["close"].astype(float), "volume": df["volume"].astype(float),
                         "source": "binance_vision", "collected_at": datetime.now(timezone.utc)})
