from datetime import datetime, timedelta, timezone

import pandas as pd

from predix.core import db
from predix.paper import simulator as sim
from predix.paper.slippage import dex_round_trip_cost_pct


def test_slippage_is_pessimistic_and_monotone():
    assert dex_round_trip_cost_pct(100, 1_000_000) < dex_round_trip_cost_pct(1000, 20_000) < dex_round_trip_cost_pct(5000, 20_000)
    assert dex_round_trip_cost_pct(1000, 0) == 100.0
    # $2k into a $20k pool: ~17% one-way impact -> round trip well above the 8% max
    assert dex_round_trip_cost_pct(2000, 20_000) > 30


def _bars(sym, closes, start):
    ts = pd.date_range(start, periods=len(closes), freq="1h", tz="UTC")
    c = pd.Series(closes, dtype=float)
    return pd.DataFrame(dict(symbol=sym, ts=ts, open=c, high=c * 1.001, low=c * 0.999, close=c, volume=1.0, source="coinbase", collected_at=datetime.now(timezone.utc)))


def test_majors_stop_and_target_and_baselines(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DATA_DIR", tmp_path)
    now = datetime.now(timezone.utc)
    start = now - timedelta(hours=30)
    db.insert_df("majors_ohlcv", _bars("BTC", [100] * 31, start))
    db.insert_df("majors_ohlcv", _bars("ETH", [50] * 31, start))
    sim.init()
    assert set(db.query("SELECT strategy FROM paper_state")["strategy"]) == set(sim.STRATEGIES)
    assert len(db.query("SELECT * FROM paper_positions WHERE strategy='hold_btc'")) == 1
    # a BUY-CANDIDATE signal for ETH with an explicit 5% stop
    db.insert_df("signals", pd.DataFrame([dict(signal_id="s1", module="majors", chain="cex", symbol="ETH", address=None, action="BUY-CANDIDATE", confidence=0.7,
                                               reasons="test", max_position_pct=10.0, invalidation="Exit if price falls 5.0% below entry", zero_risk_line=None,
                                               model_version="t", created_at=now, expires_at=now + timedelta(days=1))]))
    r = sim.step_majors()
    assert r["opened"] == 1
    pos = db.query("SELECT * FROM paper_positions WHERE strategy='system_majors' AND NOT closed").iloc[0]
    assert abs(pos["size_usd"] - 1000) < 1 and abs(pos["stop_price"] - 47.5) < 1e-6 and abs(pos["target_price"] - 54) < 1e-6
    # next day: ETH crashes through the stop
    db.insert_df("majors_ohlcv", _bars("ETH", [46] * 3, now + timedelta(minutes=1)))
    r = sim.step_majors()
    assert r["closed"] == 1
    t = db.query("SELECT * FROM paper_trades WHERE symbol='ETH'").iloc[0]
    assert t["exit_reason"] == "stop" and t["pnl_usd"] < -40 and t["exit_price"] == 47.5
    eq = sim.mark_to_market()
    assert set(eq["strategy"]) == set(sim.STRATEGIES)
    sysm = float(eq[eq.strategy == "system_majors"]["equity"].iloc[0]); btc = float(eq[eq.strategy == "hold_btc"]["equity"].iloc[0])
    assert 9940 < sysm < 9960 and 9970 < btc <= 10000
