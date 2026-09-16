from unittest.mock import patch

import pandas as pd

from predix.collector import jobs
from predix.core import db


def _batch(chain, addrs):
    return pd.DataFrame([dict(chain=chain, address=a, collected_at=pd.Timestamp.utcnow(), price_usd=1.0, liquidity_usd=20000.0, fdv=1e6,
                              vol_24h=1e4, vol_1h=1e3, buys_1h=5, sells_1h=3, buys_24h=50, sells_24h=30, chg_5m=0.0, chg_1h=1.0, chg_6h=2.0,
                              chg_24h=3.0, boosted=False, dex="raydium", pair="p", _symbol="T", _name="Tok", _pair_created_at=None) for a in addrs])


def test_discover_dedupes_excludes_quote_tokens_and_never_forgets(tmp_path, monkeypatch):
    p = tmp_path / "t.duckdb"
    monkeypatch.setattr(db, "DATA_DIR", tmp_path)
    feeds = {"gt_trending": [dict(chain="solana", address="MINT1"), dict(chain="base", address="0xABC")],
             "gt_new": [dict(chain="solana", address="MINT1"), dict(chain="solana", address="So11111111111111111111111111111111111111112")],
             "ds_profile": [dict(chain="base", address="0xabc")], "ds_boost": []}
    with patch.object(jobs.dex, "trending_pools", side_effect=lambda c: pd.DataFrame({"base_token": [f["address"] for f in feeds["gt_trending"] if f["chain"] == c]})), \
         patch.object(jobs.dex, "new_pools", side_effect=lambda c: pd.DataFrame({"base_token": [f["address"] for f in feeds["gt_new"] if f["chain"] == c]})), \
         patch.object(jobs.dex, "dexscreener_profiles", return_value=feeds["ds_profile"]), \
         patch.object(jobs.dex, "dexscreener_boosts", return_value=feeds["ds_boost"]), \
         patch.object(jobs.dex, "dexscreener_batch", side_effect=_batch):
        assert jobs.discover() == 2           # MINT1 + 0xabc (WSOL excluded, case-merged)
        assert jobs.discover() == 0           # idempotent
        toks = db.query("SELECT chain, address, first_source FROM tokens ORDER BY address")
        assert list(toks["address"]) == ["0xabc", "MINT1"]
        assert set(toks["first_source"]) == {"gt_trending"}
        # a token that later disappears from feeds stays in the universe (survivorship rule)
        feeds["gt_trending"].clear(); feeds["ds_profile"].clear()
        jobs.discover()
        assert len(db.query("SELECT * FROM tokens")) == 2
