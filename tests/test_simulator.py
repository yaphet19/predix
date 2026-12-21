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


def _daily(sym, closes, hour=0):
    end = pd.Timestamp.now(tz="UTC").normalize() - pd.Timedelta(days=1) + pd.Timedelta(hours=hour)   # yesterday
    ts = pd.date_range(end=end, periods=len(closes), freq="1D")
    c = pd.Series(closes, dtype=float)
    return pd.DataFrame(dict(symbol=sym, ts=ts, open=c, high=c, low=c, close=c, volume=1.0, source="coinbase", collected_at=datetime.now(timezone.utc)))


def test_majors_trend_rule_holds_uptrends_and_exits_on_a_break(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DATA_DIR", tmp_path)
    db.insert_df("majors_ohlcv", _daily("BTC", range(100, 210)))           # rising: above all three averages
    db.insert_df("majors_ohlcv", _daily("ETH", range(300, 190, -1)))       # falling: below all three
    sim.init()
    assert set(db.query("SELECT strategy FROM paper_state")["strategy"]) == set(sim.STRATEGIES)
    assert len(db.query("SELECT * FROM paper_positions WHERE strategy='hold_btc'")) == 1
    r = sim.step_majors()
    assert r == dict(opened=3, closed=0, holding=3, slots=6)
    pos = db.query("SELECT * FROM paper_positions WHERE strategy='system_majors' AND NOT closed")
    assert set(pos.symbol) == {"BTC"} and abs(pos.size_usd.sum() - 5000) < 1     # three of six equal slots
    assert sim.step_majors()["opened"] == 0                                     # same day again: nothing new
    db.insert_df("majors_ohlcv", _daily("BTC", [175], hour=23))               # later close yesterday: under the 20 and 50, above the 100
    r = sim.step_majors()
    assert r["closed"] == 2 and r["holding"] == 1
    t = db.query("SELECT * FROM paper_trades WHERE symbol='BTC'")
    assert set(t.exit_reason) == {"trend_off"} and (t.exit_price == 175).all() and (t.pnl_usd < 0).all()
    eq = sim.mark_to_market()
    assert set(eq["strategy"]) == set(sim.STRATEGIES)
