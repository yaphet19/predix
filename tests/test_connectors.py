import io, time, zipfile
from unittest.mock import patch

import pandas as pd
import pytest

from predix.connectors import binance_vision as bv, dex
from predix.core import http


def _zip(csv: str) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("x.csv", csv)
    return buf.getvalue()


class _Resp:
    def __init__(self, content, status=200):
        self.content, self.status_code = content, status
    def raise_for_status(self): pass


def test_klines_parse_microsecond_and_millisecond_timestamps():
    csv_us = "1785542400000000,62887.88,63024.04,62887.87,62938.01,517.27,1785545999999999,3e7,40193,232,1.4e7,0\n"
    csv_ms = "1672531200000,16500,16600,16400,16550,100,1672534799999,1e6,10,50,5e5,0\n"
    with patch.object(bv.httpx, "get", return_value=_Resp(_zip(csv_us))):
        df = bv.spot_klines_month("BTC", "2026-08")
    assert df["ts"].iloc[0] == pd.Timestamp("2026-08-01 00:00", tz="UTC") and df["close"].iloc[0] == 62938.01
    with patch.object(bv.httpx, "get", return_value=_Resp(_zip(csv_ms))):
        df = bv.spot_klines_month("BTC", "2023-01")
    assert df["ts"].iloc[0] == pd.Timestamp("2023-01-01 00:00", tz="UTC")


def test_klines_404_returns_none():
    with patch.object(bv.httpx, "get", return_value=_Resp(b"", 404)):
        assert bv.spot_klines_month("BTC", "2019-01") is None


def test_funding_parse_with_header():
    csv = "calc_time,funding_interval_hours,last_funding_rate\n1722470400000,8,0.0001\n"
    with patch.object(bv.httpx, "get", return_value=_Resp(_zip(csv))):
        df = bv.funding_month("BTC", "2024-08")
    assert df["funding_rate"].iloc[0] == 0.0001 and df["ts"].iloc[0].year == 2024


def test_evm_addresses_normalized_solana_untouched():
    assert dex.norm("base", "0xABCdef") == "0xabcdef"
    assert dex.norm("solana", "DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263") == "DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263"


def test_batch_picks_highest_liquidity_pair_and_normalizes():
    raw = [
        {"baseToken": {"address": "0xAAA", "symbol": "X", "name": "X"}, "liquidity": {"usd": 100}, "priceUsd": "1", "chainId": "base"},
        {"baseToken": {"address": "0xaaa", "symbol": "X", "name": "X"}, "liquidity": {"usd": 5000}, "priceUsd": "1.1", "chainId": "base", "boosts": {"active": 2}},
    ]
    with patch.object(dex, "get_json", return_value=raw):
        df = dex.dexscreener_batch("base", ["0xAAA"])
    assert len(df) == 1 and df.iloc[0]["address"] == "0xaaa" and df.iloc[0]["liquidity_usd"] == 5000 and bool(df.iloc[0]["boosted"])


def test_rate_limiter_spaces_calls():
    b = http._Bucket(rate=600)  # 10/sec, starts a third full (200 tokens)
    t0 = time.monotonic()
    for _ in range(205):
        b.take()
    assert time.monotonic() - t0 >= 0.4  # 5 calls beyond the initial bucket => ~0.5s at 10/s
