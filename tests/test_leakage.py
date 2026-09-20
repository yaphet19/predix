"""Rule 1 of docs/02_RESEARCH_DESIGN.md: features at as_of=t must be byte-identical when future rows are added."""
from datetime import datetime, timezone

import numpy as np
import pandas as pd

from predix.core import db
from predix.features import majors


def _klines(sym, start, days, seed):
    rng = np.random.default_rng(seed)
    ts = pd.date_range(start, periods=days * 24, freq="1h", tz="UTC")
    c = 100 * np.cumprod(1 + rng.normal(0, 0.01, len(ts)))
    return pd.DataFrame(dict(symbol=sym, ts=ts, open=c, high=c * 1.01, low=c * 0.99, close=c, volume=rng.uniform(1, 10, len(ts)),
                             source="binance_vision", collected_at=datetime.now(timezone.utc)))


def test_features_unchanged_by_future_rows(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DATA_DIR", tmp_path)
    for s, seed in (("BTC", 1), ("ETH", 2)):
        db.insert_df("majors_ohlcv", _klines(s, "2024-01-01", 150, seed))
    ts = pd.date_range("2024-01-01", periods=150 * 3, freq="8h", tz="UTC")
    db.insert_df("funding", pd.DataFrame(dict(symbol="BTC", ts=ts, funding_rate=0.0001, source="x", collected_at=datetime.now(timezone.utc))))
    db.insert_df("fear_greed", pd.DataFrame(dict(ts=pd.date_range("2024-01-01", periods=150, freq="1D", tz="UTC"), value=50, classification="n", collected_at=datetime.now(timezone.utc))))
    as_of = datetime(2024, 4, 30, tzinfo=timezone.utc)
    before = majors.build(as_of)
    # append 60 days of wild future data for both symbols, funding and fng
    for s, seed in (("BTC", 9), ("ETH", 8)):
        fut = _klines(s, "2024-05-30", 60, seed); fut[["open", "high", "low", "close"]] *= 5
        db.insert_df("majors_ohlcv", fut)
    db.insert_df("fear_greed", pd.DataFrame(dict(ts=pd.date_range("2024-05-30", periods=60, freq="1D", tz="UTC"), value=95, classification="g", collected_at=datetime.now(timezone.utc))))
    after = majors.build(as_of)
    pd.testing.assert_frame_equal(before, after)
    assert before.index.max() <= pd.Timestamp(as_of)
    assert len(before) > 200 and before[majors.FEATURES].notna().mean().mean() > 0.5


def _snaps(addr, start, n, price, liq, seed):
    rng = np.random.default_rng(seed)
    ts = pd.date_range(start, periods=n, freq="5min")
    px = price * np.cumprod(1 + rng.normal(0, 0.02, n))
    return pd.DataFrame(dict(
        chain="solana", address=addr, collected_at=ts, price_usd=px, liquidity_usd=float(liq), fdv=px * 1e6,
        vol_24h=20000.0, vol_1h=1000.0, buys_1h=10, sells_1h=8, buys_24h=200, sells_24h=190,
        chg_5m=0.0, chg_1h=0.0, chg_6h=0.0, chg_24h=0.0, boosted=False, dex="raydium", pair=addr + "p"))


def _token(addr):
    return pd.DataFrame([dict(
        chain="solana", address=addr, symbol=addr, name=addr, first_seen_at=pd.Timestamp("2024-01-01"),
        first_source="dexscreener", pair_created_at=pd.Timestamp("2024-01-01"), first_liquidity_usd=50_000.0)])


def _safety(verdict, score, checked_at, facts):
    return pd.DataFrame([dict(chain="solana", address="AAA", symbol="AAA", verdict=verdict, score=score,
                              reasons="", facts=facts, checked_at=pd.Timestamp(checked_at))])


def test_memecoin_features_unchanged_by_future_rows(tmp_path, monkeypatch):
    """Same rule for the memecoin module: build(as_of) must not move when later snapshots arrive.

    Worth its own case because this module's features are built with rolling windows and merge_asof joins to
    safety and holder tables, and an as-of join is easy to get subtly forward-looking.
    """
    from predix.features import memecoin

    monkeypatch.setattr(db, "DATA_DIR", tmp_path)
    for addr, seed in (("AAA", 3), ("BBB", 4)):
        db.insert_df("tokens", _token(addr))
        db.insert_df("token_snapshots", _snaps(addr, "2024-01-01", 300, 1.0, 50_000, seed))
    db.insert_df("safety_checks", _safety("PASS", 80.0, "2024-01-01 02:00",
                                          '{"top10_pct": 20.0, "top1_pct": 5.0, "lp_locked_pct": 90.0}'))

    as_of = datetime(2024, 1, 1, 12, 0)
    before = memecoin.build(as_of)
    assert len(before) > 100 and before["collected_at"].max() <= pd.Timestamp(as_of)

    # A wild future: prices 10x, the safety verdict flips to FAIL, a holder snapshot appears.
    for addr, seed in (("AAA", 11), ("BBB", 12)):
        db.insert_df("token_snapshots", _snaps(addr, "2024-01-02", 300, 10.0, 500_000, seed))
    db.insert_df("safety_checks", _safety("FAIL", 5.0, "2024-01-02",
                                          '{"top10_pct": 99.0, "top1_pct": 90.0, "lp_locked_pct": 0.0}'))

    pd.testing.assert_frame_equal(before, memecoin.build(as_of))
