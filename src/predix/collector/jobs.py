"""Collector jobs. Each job is idempotent, logs to source_health via the HTTP layer, and never raises
(one failing source must not stop the others). All rows carry collected_at for point-in-time features.
"""
from __future__ import annotations

import json
import logging
import uuid
from datetime import datetime, timedelta, timezone

import pandas as pd

from ..connectors import dex, helius, markets
from ..core import db
from ..core.config import settings
from ..safety.checks import fetch_facts, verdict

log = logging.getLogger("predix.collector")
CHAINS = ["solana", "base", "ethereum"]


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _alert(level: str, title: str, body: str) -> None:
    db.insert_df("alerts", pd.DataFrame([dict(alert_id=uuid.uuid4().hex[:12], level=level, title=title, body=body,
                                              created_at=_now(), acknowledged=False)]))


def discover() -> int:
    """Union of discovery feeds -> new rows in `tokens`. Returns number of newly seen tokens."""
    seen: dict[tuple[str, str], str] = {}
    feeds = [("gt_trending", lambda: [dict(chain=c, address=a) for c in CHAINS for a in dex.trending_pools(c)["base_token"]]),
             ("gt_new", lambda: [dict(chain=c, address=a) for c in CHAINS for a in dex.new_pools(c)["base_token"]]),
             ("ds_profile", dex.dexscreener_profiles), ("ds_boost", dex.dexscreener_boosts)]
    for name, fn in feeds:
        try:
            for t in fn():
                a = dex.norm(t["chain"], t["address"])
                if a not in dex.EXCLUDE[t["chain"]]:
                    seen.setdefault((t["chain"], a), name)
        except Exception as e:
            log.warning("discovery feed %s failed: %s", name, e)
    if not seen:
        return 0
    known = db.query("SELECT chain, address FROM tokens")
    known_set = set(zip(known["chain"], known["address"]))
    new = [(c, a, s) for (c, a), s in seen.items() if (c, a) not in known_set]
    if not new:
        return 0
    rows = []
    for chain in CHAINS:
        addrs = [a for c, a, _ in new if c == chain]
        if not addrs:
            continue
        try:
            snap = dex.dexscreener_batch(chain, addrs)
        except Exception as e:
            log.warning("batch stats failed for %s: %s", chain, e)
            snap = pd.DataFrame()
        meta = snap.set_index("address") if not snap.empty else pd.DataFrame()
        for c, a, s in new:
            if c != chain:
                continue
            m = meta.loc[a] if (not meta.empty and a in meta.index) else None
            rows.append(dict(chain=c, address=a, symbol=(m["_symbol"] if m is not None else None), name=(m["_name"] if m is not None else None),
                             first_seen_at=_now(), first_source=s, pair_created_at=(m["_pair_created_at"] if m is not None else None),
                             first_liquidity_usd=(float(m["liquidity_usd"]) if m is not None else None)))
        if not snap.empty:
            db.insert_df("token_snapshots", snap.drop(columns=[c for c in snap.columns if c.startswith("_")]))
    db.insert_df("tokens", pd.DataFrame(rows))
    log.info("discovered %d new tokens", len(rows))
    return len(rows)


def snapshot_young(max_age_h: int = 72) -> int:
    """5-minute stats for tokens seen in the last `max_age_h` hours (older tokens are snapshotted hourly)."""
    cutoff = _now() - timedelta(hours=max_age_h)
    toks = db.query("SELECT chain, address FROM tokens WHERE first_seen_at > ?", [cutoff])
    return _snapshot(toks)


def snapshot_old(max_age_h: int = 72, max_days: int = 30) -> int:
    lo, hi = _now() - timedelta(days=max_days), _now() - timedelta(hours=max_age_h)
    toks = db.query("SELECT chain, address FROM tokens WHERE first_seen_at BETWEEN ? AND ?", [lo, hi])
    return _snapshot(toks)


def _snapshot(toks: pd.DataFrame) -> int:
    n = 0
    for chain, g in toks.groupby("chain"):
        try:
            snap = dex.dexscreener_batch(chain, list(g["address"]))
            if not snap.empty:
                n += db.insert_df("token_snapshots", snap.drop(columns=[c for c in snap.columns if c.startswith("_")]))
                # fill metadata that was missing at discovery time
                con = db.connect()
                for _, r in snap.iterrows():
                    con.execute("UPDATE tokens SET symbol=COALESCE(symbol, ?), name=COALESCE(name, ?), pair_created_at=COALESCE(pair_created_at, ?) WHERE chain=? AND address=?",
                                [r["_symbol"], r["_name"], r["_pair_created_at"].to_pydatetime() if pd.notna(r["_pair_created_at"]) else None, chain, r["address"]])
                con.close()
        except Exception as e:
            log.warning("snapshot failed for %s: %s", chain, e)
    return n


def safety_new(limit: int = 20) -> int:
    """Safety-check tokens with no check yet (newest first), then hourly re-checks for 72h happen via safety_recheck."""
    toks = db.query("""SELECT t.chain, t.address FROM tokens t LEFT JOIN safety_checks s USING (chain, address)
                       WHERE s.address IS NULL ORDER BY t.first_seen_at DESC LIMIT ?""", [limit])
    return _check(toks)


def safety_recheck(limit: int = 15) -> int:
    toks = db.query("""SELECT t.chain, t.address FROM tokens t JOIN (SELECT chain, address, MAX(checked_at) AS last, ANY_VALUE(verdict) AS v
                       FROM safety_checks GROUP BY chain, address) s USING (chain, address)
                       WHERE t.first_seen_at > now() - INTERVAL 72 HOUR AND s.last < now() - INTERVAL 60 MINUTE
                       ORDER BY s.last LIMIT ?""", [limit])
    return _check(toks)


def _check(toks: pd.DataFrame) -> int:
    n = 0
    for _, r in toks.iterrows():
        try:
            facts = fetch_facts(r["chain"], r["address"])
            v = verdict(facts)
            prev = db.query("SELECT verdict FROM safety_checks WHERE chain=? AND address=? ORDER BY checked_at DESC LIMIT 1", [r["chain"], r["address"]])
            db.insert_df("safety_checks", pd.DataFrame([dict(chain=r["chain"], address=r["address"], symbol=facts.get("symbol"), verdict=v.verdict,
                                                              score=float(v.score), reasons=" | ".join(v.fails + v.warns),
                                                              facts=json.dumps(facts, default=str), checked_at=_now())]))
            if not prev.empty and prev.iloc[0]["verdict"] != "FAIL" and v.verdict == "FAIL":
                _alert("warning", f"Safety flipped to FAIL: {facts.get('symbol') or r['address'][:8]}", v.fails[0])
            n += 1
        except Exception as e:
            log.warning("safety check failed %s: %s", r["address"], e)
    return n


def majors_hourly() -> int:
    n = 0
    for s in markets.MAJORS:
        try:
            d = markets.coinbase_daily(s, 3).rename(columns={})
            d = d.assign(symbol=s, source="coinbase")[["symbol", "ts", "open", "high", "low", "close", "volume", "source", "collected_at"]]
            have = db.query("SELECT MAX(ts) AS m FROM majors_ohlcv WHERE symbol=? AND source='coinbase'", [s]).iloc[0]["m"]
            if pd.notna(have):
                d = d[d["ts"] > pd.Timestamp(have).tz_localize("UTC") if pd.Timestamp(have).tzinfo is None else d["ts"] > pd.Timestamp(have)]
            n += db.insert_df("majors_ohlcv", d)
        except Exception as e:
            log.warning("majors %s failed: %s", s, e)
    return n


def derivatives() -> int:
    rows = []
    for s in ["BTC", "ETH", "SOL", "XRP", "DOGE"]:
        try:
            f = markets.okx_funding(f"{s}-USDT-SWAP"); oi = markets.okx_open_interest(f"{s}-USDT-SWAP")
            rows.append(dict(symbol=s, collected_at=_now(), funding_rate=f["funding_rate"], next_funding_rate=f["next_funding_rate"], oi_ccy=oi["oi_ccy"], source="okx"))
        except Exception as e:
            log.warning("derivatives %s failed: %s", s, e)
    return db.insert_df("derivatives_live", pd.DataFrame(rows))


def fear_greed_daily() -> int:
    try:
        f = markets.fear_greed(400)
    except Exception as e:
        log.warning("fng failed: %s", e); return 0
    have = db.query("SELECT MAX(ts) AS m FROM fear_greed").iloc[0]["m"]
    if pd.notna(have):
        f = f[f["ts"] > pd.Timestamp(have, tz="UTC")]
    return db.insert_df("fear_greed", pd.DataFrame(dict(ts=f["ts"], value=f["value"], classification=f["value_classification"], collected_at=_now())))


def source_down_alerts() -> None:
    h = db.query("""SELECT source, AVG(CASE WHEN ok THEN 1 ELSE 0 END) AS rate, COUNT(*) AS n FROM source_health
                    WHERE checked_at > now() - INTERVAL 60 MINUTE GROUP BY source HAVING n >= 5 AND rate < 0.5""")
    for _, r in h.iterrows():
        _alert("error", f"Data source degraded: {r['source']}", f"Only {r['rate']:.0%} of {int(r['n'])} calls succeeded in the last hour.")


def holders(limit: int | None = None, max_age_h: int | None = None) -> int:
    """Helius holder-concentration snapshots for the youngest Solana tokens that have not failed safety.
    Budgeted (4 credits per token) so the free tier lasts a month; see config `holders`."""
    from ..core.config import key
    if not key("HELIUS_API_KEY"):
        return 0
    cfg = settings().get("holders", {})
    limit = limit or int(cfg.get("max_tokens_per_run", 60)); max_age_h = max_age_h or int(cfg.get("max_age_h", 24))
    toks = db.query("""SELECT t.address FROM tokens t
                       LEFT JOIN (SELECT chain, address, ARG_MAX(verdict, checked_at) AS v FROM safety_checks GROUP BY chain, address) s USING (chain, address)
                       WHERE t.chain='solana' AND t.first_seen_at > ? AND COALESCE(s.v, 'WARN') <> 'FAIL'
                       ORDER BY t.first_seen_at DESC LIMIT ?""", [_now() - timedelta(hours=max_age_h), limit])
    rows = []
    for a in toks["address"]:
        try:
            rows.append(helius.holder_snapshot(a))
        except Exception as e:
            log.warning("holders %s failed: %s", a[:8], e)
            if "HELIUS_API_KEY" in str(e) or "HTTP 401" in str(e) or "HTTP 429" in str(e):
                break
    return db.insert_df("holder_snapshots", pd.DataFrame(rows))
