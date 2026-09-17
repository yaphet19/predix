import json
from datetime import datetime, timedelta, timezone

import pandas as pd
import respx
from httpx import Response

from predix import remote, seed
from predix.core import db


def test_sync_pulls_newer_remote_and_skips_older(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DATA_DIR", tmp_path)
    monkeypatch.setattr(remote, "CACHE", tmp_path / "remote")
    # build a "remote" export in a separate DB
    other = tmp_path / "other"
    db.insert_df("tokens", pd.DataFrame([dict(chain="solana", address="REMOTE", symbol="R", name="R", first_seen_at=datetime.now(timezone.utc),
                                              first_source="gt_new", pair_created_at=None, first_liquidity_usd=1.0)]), other / "predix.duckdb")
    monkeypatch.setattr(db, "DATA_DIR", other); man = seed.export(tmp_path / "exp"); monkeypatch.setattr(db, "DATA_DIR", tmp_path)
    base = "https://example.test/data/seed"
    with respx.mock:
        respx.get(f"{base}/manifest.json").mock(return_value=Response(200, json=man))
        for t in seed.TABLES:
            respx.get(f"{base}/{t}.parquet").mock(return_value=Response(200, content=(tmp_path / "exp" / f"{t}.parquet").read_bytes()))
        r = remote.sync(base)
        assert r["status"] == "synced"
        assert list(db.query("SELECT address FROM tokens")["address"]) == ["REMOTE"]
        # local now has newer data than the remote export -> no overwrite
        db.insert_df("token_snapshots", pd.DataFrame([dict(chain="solana", address="LOCAL", collected_at=datetime.now(timezone.utc) + timedelta(minutes=1),
                                                            price_usd=1.0, liquidity_usd=1.0, fdv=1.0, vol_24h=1.0, vol_1h=1.0, buys_1h=1, sells_1h=1, buys_24h=1,
                                                            sells_24h=1, chg_5m=0.0, chg_1h=0.0, chg_6h=0.0, chg_24h=0.0, boosted=False, dex="d", pair="p")]))
        assert remote.sync(base)["status"].startswith("local is newer")
        assert len(db.query("SELECT * FROM token_snapshots")) == 1


def test_sync_never_raises(monkeypatch, tmp_path):
    monkeypatch.setattr(db, "DATA_DIR", tmp_path)
    with respx.mock:
        respx.get("https://example.test/x/manifest.json").mock(return_value=Response(404))
        assert remote.sync("https://example.test/x")["status"].startswith("no remote data")
        respx.get("https://example.test/y/manifest.json").mock(return_value=Response(500))
        assert remote.sync("https://example.test/y")["status"].startswith("failed")
