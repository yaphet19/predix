"""Paper-trading simulator. Advisory-only system: this is the ONLY place trades exist, and they are hypothetical.

Strategies tracked side by side from the same start date and capital:
  system_majors   - acts on majors BUY-CANDIDATE signals with the risk rules and exit rules
  memecoin_rules  - acts on the memecoin rules watchlist (research track record; not a recommendation to you)
  hold_btc        - buys BTC on day one and holds
  ew_top10        - equal-weight basket of 10 large caps, bought on day one and held
Fills: next available price after the signal, costs and slippage charged, stops assumed to hit before targets
when both are inside one bar (pessimistic).
"""
from __future__ import annotations

import logging
import uuid
from datetime import datetime, timedelta, timezone

import pandas as pd

from ..core import db
from ..core.config import settings
from .slippage import cex_round_trip_cost_pct, dex_round_trip_cost_pct

log = logging.getLogger("predix.paper")
START_CAPITAL = 10_000.0
EW10 = ["BTC", "ETH", "SOL", "XRP", "BNB", "DOGE", "ADA", "AVAX", "LINK", "DOT"]
STRATEGIES = ["system_majors", "memecoin_rules", "hold_btc", "ew_top10"]


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _state(strategy: str) -> pd.Series | None:
    s = db.query("SELECT * FROM paper_state WHERE strategy=?", [strategy])
    return None if s.empty else s.iloc[0]


def _set_cash(strategy: str, cash: float) -> None:
    con = db.connect(); con.execute("UPDATE paper_state SET cash=?, updated_at=? WHERE strategy=?", [cash, _now(), strategy]); con.close()


def _open_positions(strategy: str) -> pd.DataFrame:
    return db.query("SELECT * FROM paper_positions WHERE strategy=? AND NOT closed", [strategy])


def _latest_majors_price(symbol: str) -> tuple[float, datetime] | None:
    r = db.query("SELECT close, ts FROM majors_ohlcv WHERE symbol=? ORDER BY ts DESC LIMIT 1", [symbol])
    return None if r.empty else (float(r.iloc[0]["close"]), r.iloc[0]["ts"])


def _open(strategy: str, module: str, symbol: str, chain: str, address: str | None, price: float, size_usd: float, cost_pct: float,
          stop_pct: float | None, tp_pct: float | None, time_stop_h: float | None, liquidity: float | None, signal_id: str | None) -> None:
    cost = size_usd * cost_pct / 100
    qty = (size_usd - cost / 2) / price          # half the round-trip cost paid on entry
    db.insert_df("paper_positions", pd.DataFrame([dict(
        position_id=uuid.uuid4().hex[:12], strategy=strategy, module=module, symbol=symbol, chain=chain, address=address, qty=qty, entry_price=price,
        entry_time=_now(), size_usd=size_usd, cost_usd=cost / 2, stop_price=price * (1 - stop_pct / 100) if stop_pct else None,
        target_price=price * (1 + tp_pct / 100) if tp_pct else None, time_stop=(_now() + timedelta(hours=time_stop_h)) if time_stop_h else None,
        trail_high=price, tp_taken=False, entry_liquidity=liquidity, signal_id=signal_id, closed=False)]))


def _close(pos: pd.Series, price: float, reason: str, frac: float = 1.0) -> float:
    qty = float(pos["qty"]) * frac
    exit_cost = qty * price * (float(pos["cost_usd"]) / float(pos["size_usd"]))   # same %-cost on the way out
    proceeds = qty * price - exit_cost
    pnl = proceeds - qty * float(pos["entry_price"]) - float(pos["cost_usd"]) * frac
    db.insert_df("paper_trades", pd.DataFrame([dict(trade_id=uuid.uuid4().hex[:12], module=pos["module"], symbol=pos["symbol"], chain=pos["chain"], side="long",
                                                    qty=qty, entry_price=float(pos["entry_price"]), entry_time=pos["entry_time"], exit_price=price, exit_time=_now(),
                                                    fees_usd=float(pos["cost_usd"]) * frac + exit_cost, slippage_usd=0.0, pnl_usd=pnl, exit_reason=reason, signal_id=pos["signal_id"])]))
    con = db.connect()
    if frac >= 0.999:
        con.execute("UPDATE paper_positions SET closed=TRUE WHERE position_id=?", [pos["position_id"]])
    else:
        con.execute("UPDATE paper_positions SET qty=qty-?, tp_taken=TRUE WHERE position_id=?", [qty, pos["position_id"]])
    con.close()
    return proceeds


def init() -> None:
    """Create state rows and buy the baselines once."""
    for s in STRATEGIES:
        if _state(s) is None:
            db.insert_df("paper_state", pd.DataFrame([dict(strategy=s, cash=START_CAPITAL, started_at=_now(), start_capital=START_CAPITAL, updated_at=_now())]))
    if _open_positions("hold_btc").empty:
        p = _latest_majors_price("BTC")
        if p:
            _open("hold_btc", "baseline", "BTC", "cex", None, p[0], START_CAPITAL, cex_round_trip_cost_pct(), None, None, None, None, None)
            _set_cash("hold_btc", 0.0)
    if _open_positions("ew_top10").empty:
        cash = START_CAPITAL
        for s in EW10:
            p = _latest_majors_price(s)
            if p:
                _open("ew_top10", "baseline", s, "cex", None, p[0], START_CAPITAL / len(EW10), cex_round_trip_cost_pct(), None, None, None, None, None)
                cash -= START_CAPITAL / len(EW10)
        _set_cash("ew_top10", cash)


def _equity(strategy: str, price_fn) -> float:
    st = _state(strategy)
    pos = _open_positions(strategy)
    val = 0.0
    for _, p in pos.iterrows():
        px = price_fn(p)
        if px is not None:
            val += float(p["qty"]) * px
    return float(st["cash"]) + val


def step_majors() -> dict:
    """Daily: manage open majors positions against the latest daily bar, then open new ones from active BUY-CANDIDATE signals."""
    cfg = settings()["risk"]; ex = settings()["exits"]["majors"]
    strat = "system_majors"
    st = _state(strat); cash = float(st["cash"])
    bars = db.query("""SELECT symbol, ts, open, high, low, close FROM majors_ohlcv WHERE ts >= now() - INTERVAL 2 DAY ORDER BY ts""")
    if bars.empty:
        return dict(opened=0, closed=0)
    day = bars.groupby("symbol").agg(high=("high", "max"), low=("low", "min"), close=("close", "last"), open=("open", "first"))
    closed = opened = 0
    btc = db.query("SELECT close FROM majors_ohlcv WHERE symbol='BTC' ORDER BY ts DESC LIMIT 31*24")["close"]
    regime_off = len(btc) > 30 * 24 and btc.iloc[0] / btc.iloc[-1] - 1 < -0.05 and btc.iloc[0] / btc.iloc[min(7 * 24, len(btc) - 1)] - 1 < 0
    for _, p in _open_positions(strat).iterrows():
        if p["symbol"] not in day.index:
            continue
        d = day.loc[p["symbol"]]
        if d["low"] <= p["stop_price"]:
            cash += _close(p, float(p["stop_price"]), "stop"); closed += 1
        elif d["high"] >= p["target_price"]:
            cash += _close(p, float(p["target_price"]), "target"); closed += 1
        elif pd.Timestamp(p["time_stop"], tz="UTC") <= pd.Timestamp(_now()):
            cash += _close(p, float(d["close"]), "time_stop"); closed += 1
        elif regime_off:
            cash += _close(p, float(d["close"]), "regime_flip"); closed += 1
    held = set(_open_positions(strat)["symbol"])
    sig = db.query("""SELECT * FROM signals WHERE module='majors' AND action='BUY-CANDIDATE' AND expires_at > now() ORDER BY confidence DESC""")
    equity = _equity(strat, lambda p: (day.loc[p["symbol"], "close"] if p["symbol"] in day.index else None))
    core_cap, other_cap = cfg["majors_core"]["bucket_cap_pct"], cfg["majors_other"]["bucket_cap_pct"]
    exposure = equity - cash
    for _, s in sig.iterrows():
        if s["symbol"] in held or s["symbol"] not in day.index or regime_off:
            continue
        size = min(float(s["max_position_pct"]) / 100 * equity, cash * 0.98)
        if size < 50 or (exposure + size) / equity > (core_cap + other_cap) / 100 or cash / equity < cfg["min_cash_pct"] / 100:
            continue
        px = float(day.loc[s["symbol"], "close"])
        stop = float(str(s["invalidation"]).split("falls ")[1].split("%")[0]) if "falls " in str(s["invalidation"]) else ex["stop_pct"]
        _open(strat, "majors", s["symbol"], "cex", None, px, size, cex_round_trip_cost_pct(), stop, ex["tp_pct"], ex["time_stop_d"] * 24, None, s["signal_id"])
        cash -= size; exposure += size; held.add(s["symbol"]); opened += 1
    _set_cash(strat, cash)
    return dict(opened=opened, closed=closed)


def step_memecoins() -> dict:
    """Every few minutes: manage memecoin rules positions against the latest snapshots; open from fresh WATCH-rules signals."""
    cfg = settings()["risk"]["memecoin"]; ex = settings()["exits"]["memecoin"]; maxcost = settings()["costs"]["max_round_trip_cost_pct"]
    strat = "memecoin_rules"
    st = _state(strat); cash = float(st["cash"])
    closed = opened = 0
    pos = _open_positions(strat)
    for _, p in pos.iterrows():
        snap = db.query("SELECT price_usd, liquidity_usd, collected_at FROM token_snapshots WHERE chain=? AND address=? AND collected_at > ? ORDER BY collected_at DESC LIMIT 2",
                        [p["chain"], p["address"], p["entry_time"]])
        if snap.empty:
            continue
        px, liq = float(snap.iloc[0]["price_usd"]), float(snap.iloc[0]["liquidity_usd"])
        entry, high = float(p["entry_price"]), max(float(p["trail_high"]), px)
        con = db.connect(); con.execute("UPDATE paper_positions SET trail_high=? WHERE position_id=?", [high, p["position_id"]]); con.close()
        liq_drop = (liq / float(p["entry_liquidity"]) - 1) * 100 if p["entry_liquidity"] else 0
        if px <= 0 or liq < 1000:
            cash += _close(p, max(px, 0.0), "liquidity_gone"); closed += 1
        elif liq_drop < -ex["liquidity_drop_1h_pct"]:
            cash += _close(p, px * (1 - dex_round_trip_cost_pct(float(p["qty"]) * px, liq) / 200), "liquidity_drop"); closed += 1
        elif px <= entry * (1 - ex["stop_pct"] / 100):
            cash += _close(p, px, "stop"); closed += 1
        elif not p["tp_taken"] and px >= entry * (1 + ex["tp1_pct"] / 100):
            cash += _close(p, px, "take_profit_half", ex["tp1_sell_frac"]); closed += 1
        elif p["tp_taken"] and px <= high * (1 - ex["trail_pct"] / 100):
            cash += _close(p, px, "trailing_stop"); closed += 1
        elif pd.Timestamp(p["time_stop"], tz="UTC") <= pd.Timestamp(_now()):
            cash += _close(p, px, "time_stop"); closed += 1
    held = set(_open_positions(strat)["address"])
    sig = db.query("""SELECT * FROM signals WHERE module='memecoin' AND action='WATCH' AND reasons LIKE 'RULES-BASELINE%' AND expires_at > now()
                      AND created_at > now() - INTERVAL 20 MINUTE ORDER BY created_at DESC""")
    equity = _equity(strat, lambda p: _mc_price(p))
    exposure = equity - cash
    for _, s in sig.iterrows():
        if s["address"] in held or (exposure / equity) >= cfg["bucket_cap_pct"] / 100:
            continue
        snap = db.query("SELECT price_usd, liquidity_usd FROM token_snapshots WHERE chain=? AND address=? ORDER BY collected_at DESC LIMIT 1", [s["chain"], s["address"]])
        if snap.empty or snap.iloc[0]["price_usd"] <= 0:
            continue
        px, liq = float(snap.iloc[0]["price_usd"]), float(snap.iloc[0]["liquidity_usd"])
        size = min(cfg["per_position_pct"] / 100 * equity, liq * cfg["max_pct_of_pool_liquidity"] / 100, cash * 0.98)
        cost = dex_round_trip_cost_pct(size, liq)
        if size < 20 or cost > maxcost:
            continue
        _open(strat, "memecoin", s["symbol"] or s["address"][:6], s["chain"], s["address"], px, size, cost, ex["stop_pct"], ex["tp1_pct"], ex["time_stop_h"], liq, s["signal_id"])
        cash -= size; exposure += size; held.add(s["address"]); opened += 1
    _set_cash(strat, cash)
    return dict(opened=opened, closed=closed)


def _mc_price(p: pd.Series) -> float | None:
    r = db.query("SELECT price_usd FROM token_snapshots WHERE chain=? AND address=? ORDER BY collected_at DESC LIMIT 1", [p["chain"], p["address"]])
    return None if r.empty else float(r.iloc[0]["price_usd"])


def mark_to_market() -> pd.DataFrame:
    rows = []
    ts = _now()
    for s in STRATEGIES:
        if _state(s) is None:
            continue
        fn = _mc_price if s == "memecoin_rules" else (lambda p: (_latest_majors_price(p["symbol"]) or (None,))[0])
        rows.append(dict(ts=ts, strategy=s, equity=_equity(s, fn)))
    df = pd.DataFrame(rows)
    db.insert_df("paper_equity", df)
    return df
