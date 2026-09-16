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
