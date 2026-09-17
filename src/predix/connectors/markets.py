"""Majors market data from US-accessible, keyless public endpoints."""
from __future__ import annotations

from datetime import datetime, timezone

import pandas as pd

from ..core.http import get_json

COINBASE = "https://api.exchange.coinbase.com"
MAJORS = ["BTC", "ETH", "SOL", "XRP", "BNB", "DOGE", "ADA", "AVAX", "LINK", "DOT", "LTC", "SUI", "ATOM", "UNI", "AAVE"]


def coinbase_daily(symbol: str, days: int = 300) -> pd.DataFrame:
    """Daily candles [time, low, high, open, close, volume], oldest first. Max 300 per call."""
    raw = get_json("coinbase", f"{COINBASE}/products/{symbol}-USD/candles", {"granularity": 86400})
    df = pd.DataFrame(raw, columns=["ts", "low", "high", "open", "close", "volume"])
    df["ts"] = pd.to_datetime(df["ts"], unit="s", utc=True)
    df = df.sort_values("ts").tail(days).reset_index(drop=True)
    df["collected_at"] = datetime.now(timezone.utc)
    return df


def fear_greed(limit: int = 90) -> pd.DataFrame:
    raw = get_json("fear_greed", "https://api.alternative.me/fng/", {"limit": limit, "format": "json"})
    df = pd.DataFrame(raw["data"])[["value", "value_classification", "timestamp"]]
    df["value"] = df["value"].astype(int)
    df["ts"] = pd.to_datetime(df["timestamp"].astype(int), unit="s", utc=True)
    return df.sort_values("ts").reset_index(drop=True)


def okx_funding(inst: str = "BTC-USDT-SWAP") -> dict:
    raw = get_json("okx", "https://www.okx.com/api/v5/public/funding-rate", {"instId": inst})
    d = raw["data"][0]
    return {"inst": inst, "funding_rate": float(d["fundingRate"]), "next_funding_rate": float(d.get("nextFundingRate") or 0)}


def okx_open_interest(inst: str = "BTC-USDT-SWAP") -> dict:
    raw = get_json("okx", "https://www.okx.com/api/v5/public/open-interest", {"instType": "SWAP", "instId": inst})
    d = raw["data"][0]
    return {"inst": inst, "oi_contracts": float(d["oi"]), "oi_ccy": float(d["oiCcy"])}


def regime(btc: pd.DataFrame, fng_value: int) -> dict:
    """Plain-language market regime from BTC trend and sentiment. Used as a feature and shown in the UI."""
    c = btc["close"]
    r7 = c.iloc[-1] / c.iloc[-8] - 1 if len(c) > 8 else 0.0
    r30 = c.iloc[-1] / c.iloc[-31] - 1 if len(c) > 31 else 0.0
    vol30 = c.pct_change().tail(30).std() * (365 ** 0.5)
    if r30 > 0.05 and r7 > 0:
        label, note = "RISK-ON", "BTC is trending up over both 7 and 30 days. Memecoin speculation usually runs hotter here, and so do blow-ups."
    elif r30 < -0.05 and r7 < 0:
        label, note = "RISK-OFF", "BTC is trending down. New memecoins die faster and majors signals are less reliable; the system sizes down."
    else:
        label, note = "MIXED", "No clear BTC trend. Expect chop; the system demands higher confidence before flagging anything."
    if fng_value >= 75:
        note += " Sentiment is in Extreme Greed, which historically precedes pullbacks more often than not."
    elif fng_value <= 25:
        note += " Sentiment is in Extreme Fear, which historically has been a better time to accumulate majors than to chase memecoins."
    return {"label": label, "btc_7d": r7, "btc_30d": r30, "btc_vol_30d_ann": vol30, "fng": fng_value, "note": note}
