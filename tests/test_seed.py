from datetime import datetime, timezone

import pandas as pd

from predix import seed
from predix.core import db


def test_export_then_replace_load_roundtrip(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DATA_DIR", tmp_path)
    db.insert_df("tokens", pd.DataFrame([dict(chain="solana", address="M", symbol="S", name="N", first_seen_at=datetime.now(timezone.utc),
                                              first_source="gt_new", pair_created_at=None, first_liquidity_usd=1.0)]))
    db.insert_df("paper_state", pd.DataFrame([dict(strategy="hold_btc", cash=1.0, started_at=datetime.now(timezone.utc), start_capital=1.0, updated_at=datetime.now(timezone.utc))]))
    man = seed.export(tmp_path / "seed")
    assert man["tables"]["tokens"] == 1 and (tmp_path / "seed" / "manifest.json").exists()
    con = db.connect(); con.execute("DELETE FROM tokens"); con.execute("UPDATE paper_state SET cash=99"); con.close()
    assert seed.load(tmp_path / "seed")["tokens"] == 1                        # fills only empty tables
    assert db.query("SELECT cash FROM paper_state").iloc[0, 0] == 99
    seed.load(tmp_path / "seed", replace=True)
    assert db.query("SELECT cash FROM paper_state").iloc[0, 0] == 1.0         # replace restores the exported state
