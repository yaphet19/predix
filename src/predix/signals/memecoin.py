"""Memecoin module, rules stage (no validated ML model yet, so nothing is ever BUY-CANDIDATE here).

Safety gate first. Then a transparent rules baseline decides WATCH vs AVOID. WATCH signals whose reasons
start with 'RULES-BASELINE' are paper-traded by the simulator so a measured track record accumulates.
Every signal carries a plain 'why this could go to zero' line built from the actual facts.
"""
from __future__ import annotations

import json
import uuid
from datetime import datetime, timedelta, timezone

import pandas as pd

from ..core import db
from ..core.config import settings
from ..paper.slippage import dex_round_trip_cost_pct


def _death_rate(age_h_max: int = 72) -> tuple[float, int] | None:
    """Share of tokens (seen ≥24h ago) whose liquidity fell below $1k or price fell >50% within 24h of first sight."""
    q = db.query("""
        WITH first AS (SELECT chain, address, first_seen_at, first_liquidity_usd FROM tokens WHERE first_seen_at < now() - INTERVAL 24 HOUR),
        f0 AS (SELECT s.chain, s.address, arg_min(s.price_usd, s.collected_at) p0 FROM token_snapshots s JOIN first USING (chain, address) GROUP BY 1,2),
        later AS (SELECT s.chain, s.address, MIN(s.price_usd) pmin, MIN(s.liquidity_usd) lmin FROM token_snapshots s JOIN first USING (chain, address)
                  WHERE s.collected_at BETWEEN first.first_seen_at AND first.first_seen_at + INTERVAL 24 HOUR GROUP BY 1,2)
        SELECT COUNT(*) n, AVG(CASE WHEN lmin < 1000 OR pmin < 0.5 * p0 THEN 1 ELSE 0 END) dead FROM f0 JOIN later USING (chain, address)""")
    if q.empty or q.iloc[0]["n"] < 30:
        return None
    return float(q.iloc[0]["dead"]), int(q.iloc[0]["n"])


def zero_line(facts: dict, snap: pd.Series, age_h: float | None, death: tuple[float, int] | None) -> str:
    bits = []
    liq = float(snap["liquidity_usd"] or 0)
    if liq:
        impact = dex_round_trip_cost_pct(1000, liq)
        bits.append(f"liquidity is ${liq:,.0f}, so a $1,000 round trip costs about {impact:.0f}% in slippage and fees")
    if facts.get("creator_pct"):
        bits.append(f"the creator wallet still holds {facts['creator_pct']:.0f}% of supply")
    if facts.get("top10_pct"):
        bits.append(f"the top 10 wallets hold {facts['top10_pct']:.0f}%")
    lp = max(facts.get("lp_locked_pct") or 0, facts.get("lp_burned_pct") or 0)
    if facts.get("lp_locked_pct") is None and facts.get("lp_burned_pct") is None:
        bits.append("we could not verify that liquidity is locked")
    elif lp < 50:
        bits.append(f"only {lp:.0f}% of liquidity is locked, the rest can be pulled at any moment")
    if age_h is not None:
        bits.append(f"the token is {age_h:.0f} hours old")
    if death:
        bits.append(f"{death[0]:.0%} of the {death[1]} tokens this system has watched lost more than half their value or their liquidity within 24 hours")
    if snap.get("boosted"):
        bits.append("its visibility is paid promotion (DexScreener boost)")
    return "Why this could go to zero: " + "; ".join(bits) + "." if bits else "Why this could go to zero: new memecoins have no floor; most lose most of their value."


def generate() -> pd.DataFrame:
    cfg = settings(); costs = cfg["costs"]
    rows = db.query("""
        WITH last_snap AS (SELECT * FROM token_snapshots QUALIFY row_number() OVER (PARTITION BY chain, address ORDER BY collected_at DESC) = 1),
             prev_snap AS (SELECT chain, address, liquidity_usd AS liq_prev, price_usd AS price_prev FROM token_snapshots
                           WHERE collected_at < now() - INTERVAL 55 MINUTE QUALIFY row_number() OVER (PARTITION BY chain, address ORDER BY collected_at DESC) = 1),
             last_safe AS (SELECT * FROM safety_checks QUALIFY row_number() OVER (PARTITION BY chain, address ORDER BY checked_at DESC) = 1),
             last_hold AS (SELECT chain, address, top1_wallet_pct AS h_top1, top10_wallet_pct AS h_top10, collected_at AS h_at FROM holder_snapshots
                           WHERE collected_at > now() - INTERVAL 2 HOUR QUALIFY row_number() OVER (PARTITION BY chain, address ORDER BY collected_at DESC) = 1),
             prev_hold AS (SELECT chain, address, top10_wallet_pct AS h_top10_prev FROM holder_snapshots
                           WHERE collected_at < now() - INTERVAL 55 MINUTE QUALIFY row_number() OVER (PARTITION BY chain, address ORDER BY collected_at DESC) = 1)
        SELECT t.chain, t.address, COALESCE(t.symbol, c.symbol) AS symbol, t.name, t.first_seen_at, t.pair_created_at, s.*, p.liq_prev, p.price_prev, c.verdict, c.score, c.facts, c.reasons AS safety_reasons,
               h.h_top1, h.h_top10, hp.h_top10_prev
        FROM tokens t JOIN last_snap s USING (chain, address) LEFT JOIN prev_snap p USING (chain, address) LEFT JOIN last_safe c USING (chain, address)
             LEFT JOIN last_hold h USING (chain, address) LEFT JOIN prev_hold hp USING (chain, address)
        WHERE t.first_seen_at > now() - INTERVAL 72 HOUR
          AND s.collected_at > now() - INTERVAL 2 HOUR
          AND NOT (COALESCE(c.verdict, '') = 'FAIL' AND s.liquidity_usd < 1000)   -- dead + failed: nothing left to say""")
    if rows.empty:
        return pd.DataFrame()
    death = _death_rate()
    now = datetime.now(timezone.utc)
    # cooldown: never re-enter a token the paper book traded in the last 24h (rug exits were being re-bought minutes later)
    rt = db.query("""SELECT DISTINCT p.chain, p.address FROM paper_trades t JOIN paper_positions p ON p.signal_id = t.signal_id
                     WHERE t.module='memecoin' AND t.exit_time > now() - INTERVAL 24 HOUR""")
    recently_traded = set(zip(rt["chain"], rt["address"])) if not rt.empty else set()
    out = []
    for _, r in rows.iterrows():
        facts = json.loads(r["facts"]) if isinstance(r["facts"], str) else {}
        age_h = (now - pd.Timestamp(r["pair_created_at"], tz="UTC")).total_seconds() / 3600 if pd.notna(r["pair_created_at"]) else None
        liq = float(r["liquidity_usd"] or 0)
        cost = dex_round_trip_cost_pct(100, liq)
        reasons, action = [], "WATCH"
        if pd.isna(r["verdict"]):
            action, reasons = "WATCH", ["Safety check pending: no opinion until it completes."]
        elif r["verdict"] == "FAIL":
            action, reasons = "AVOID", ["Failed safety gate: " + (r["safety_reasons"].split(" | ")[0] if isinstance(r.get("safety_reasons"), str) and r["safety_reasons"] else "hard rule")]
        elif liq < 10_000 or cost > costs["max_round_trip_cost_pct"]:
            action, reasons = "AVOID", [f"Too expensive to trade: liquidity ${liq:,.0f}, round-trip cost ~{cost:.0f}%"]
        else:
            top10 = facts.get("top10_pct")
            # Helius wallet-only concentration (pool vaults excluded) is more honest than the safety sources' raw top-10; prefer it when fresh
            h_top10 = float(r["h_top10"]) if pd.notna(r.get("h_top10")) else None
            h_top1 = float(r["h_top1"]) if pd.notna(r.get("h_top1")) else None
            h_chg = (h_top10 - float(r["h_top10_prev"])) if h_top10 is not None and pd.notna(r.get("h_top10_prev")) else None
            if h_top10 is not None:
                top10 = h_top10
            holders_ok = (h_top1 is None or h_top1 < 30) and (h_chg is None or h_chg < 10)      # no single whale, no accumulation into few wallets
            buys, sells = int(r["buys_1h"] or 0), int(r["sells_1h"] or 0)
            liq_chg = (liq / float(r["liq_prev"]) - 1) * 100 if pd.notna(r.get("liq_prev")) and r["liq_prev"] else None
            lp_secured = max(facts.get("lp_locked_pct") or 0, facts.get("lp_burned_pct") or 0)
            lp_ok = lp_secured >= 50 or facts.get("lp_lock_applicable") is False      # V3-style pools have no lockable LP
            rule_ok = (25_000 <= liq <= 3_000_000 and age_h is not None and age_h < 48 and buys > sells and (top10 is None or top10 < 40)
                       and (liq_chg is None or liq_chg > -20) and not r["boosted"] and r["verdict"] == "PASS" and lp_ok
                       and holders_ok and (r["chain"], r["address"]) not in recently_traded)
            if not lp_ok and r["verdict"] == "PASS":
                reasons.append("liquidity lock not verified (blocks rules baseline)")
            reasons = [f"safety {r['verdict']} ({int(r['score'])}/100)", f"liquidity ${liq:,.0f}", f"1h buys/sells {buys}/{sells}",
                       f"24h volume ${float(r['vol_24h'] or 0):,.0f}", f"1h change {float(r['chg_1h'] or 0):+.0f}%"]
            if h_top10 is not None:
                reasons.append(f"top-10 wallets hold {h_top10:.0f}% (pools excluded)" + (f", {h_chg:+.0f} pts in 1h" if h_chg is not None else "") + (f", largest wallet {h_top1:.0f}%" if h_top1 else ""))
            elif top10 is not None:
                reasons.append(f"top-10 hold {top10:.0f}%")
            if liq_chg is not None:
                reasons.append(f"liquidity 1h {liq_chg:+.0f}%")
            if r["boosted"]:
                reasons.append("paid boost active (risk)")
            if rule_ok:
                reasons.insert(0, "RULES-BASELINE candidate (paper-traded for research, not a buy recommendation)")
        size = cfg["risk"]["memecoin"]["per_position_pct"] if action != "AVOID" else 0.0
        size = min(size, (liq * cfg["risk"]["memecoin"]["max_pct_of_pool_liquidity"] / 100) / 10_000 * 100) if liq else 0.0
        inval = (f"Exit if price falls {cfg['exits']['memecoin']['stop_pct']}% from entry, if liquidity drops more than {cfg['exits']['memecoin']['liquidity_drop_1h_pct']}% in an hour, "
                 f"if any safety re-check flips to FAIL, or after {cfg['exits']['memecoin']['time_stop_h']} hours. Take half off at +{cfg['exits']['memecoin']['tp1_pct']}%, "
                 f"then trail the rest {cfg['exits']['memecoin']['trail_pct']}% below the high.")
        out.append(dict(signal_id=uuid.uuid4().hex[:12], module="memecoin", chain=r["chain"], symbol=r["symbol"], address=r["address"], action=action,
                        confidence=None, reasons="; ".join(reasons), max_position_pct=round(float(size), 2), invalidation=inval,
                        zero_risk_line=zero_line(facts, r, age_h, death), model_version="memecoin_rules_v0", created_at=now, expires_at=now + timedelta(minutes=30)))
    return pd.DataFrame(out)


def publish() -> pd.DataFrame:
    sig = generate()
    con = db.connect()
    con.execute("UPDATE signals SET expires_at = now() WHERE module='memecoin' AND expires_at > now()")
    # keep the table small: expired routine memecoin rows go after 24h; rules-baseline rows are kept (they back the paper record)
    con.execute("DELETE FROM signals WHERE module='memecoin' AND expires_at < now() - INTERVAL 24 HOUR AND reasons NOT LIKE 'RULES-BASELINE%'")
    con.close()
    if not sig.empty:
        db.insert_df("signals", sig)
    return sig
