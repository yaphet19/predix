from datetime import datetime, timedelta, timezone

import pandas as pd

from predix import report
from predix.core import db


def _seed_paper(tmp_path):
    t0 = datetime(2026, 9, 16, 22, 0, tzinfo=timezone.utc)
    eq = [dict(ts=t0 + timedelta(minutes=15 * i), strategy=s, equity=10_000 + i * m)
          for i, m in enumerate([0, 5, -3, 9]) for s, m in [(s, m) for s in report.ORDER]]
    rows = []
    for i in range(6):
        for s in report.ORDER:
            rows.append(dict(ts=t0 + timedelta(minutes=15 * i), strategy=s, equity=10_000 + i * (7 if s == "hold_btc" else -4)))
    db.insert_df("paper_equity", pd.DataFrame(rows))
    db.insert_df("paper_trades", pd.DataFrame([
        dict(trade_id="a", module="memecoin", symbol="AAA", chain="solana", side="buy", qty=1.0, entry_price=1.0,
             entry_time=t0, exit_price=1.5, exit_time=t0 + timedelta(hours=1), fees_usd=1.0, slippage_usd=1.0,
             pnl_usd=40.0, exit_reason="take_profit_half", signal_id="s1"),
        dict(trade_id="b", module="memecoin", symbol="BBB", chain="solana", side="buy", qty=1.0, entry_price=1.0,
             entry_time=t0, exit_price=0.1, exit_time=t0 + timedelta(hours=2), fees_usd=1.0, slippage_usd=1.0,
             pnl_usd=-90.0, exit_reason="liquidity_drop", signal_id="s2")]))


def test_report_renders_a_self_contained_page(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DATA_DIR", tmp_path)
    monkeypatch.setattr(report, "OUT", tmp_path / "site" / "index.html")
    _seed_paper(tmp_path)
    now = datetime.now(timezone.utc)
    db.insert_df("signals", pd.DataFrame([dict(
        signal_id="x", module="memecoin", chain="solana", symbol="ZZZ", address="M", action="WATCH", confidence=None,
        reasons="safety PASS (80/100); liquidity $50,000", max_position_pct=1.0, invalidation="stop 30%",
        zero_risk_line="Why this could go to zero: liquidity is not locked.", model_version="v0",
        created_at=now, expires_at=now + timedelta(minutes=30))]))

    out = report.build()
    doc = out.read_text()
    assert doc.startswith("<!doctype html>") and doc.rstrip().endswith("</html>")
    # self-contained: nothing is fetched at render time, so any static host (or file://) serves it.
    # (An SVG xmlns is a namespace identifier, not a request, so match fetching attributes rather than the bare scheme.)
    import re
    fetches = re.findall(r'(?:src|href|@import\s+url\()\s*=?\s*["\']?(https?://[^"\')\s>]+)', doc)
    assert fetches == [], fetches
    assert "<script src" not in doc and "stylesheet" not in doc
    assert "ZZZ" in doc and "could go to zero" in doc
    assert "not advice" in doc
    assert "take profit half" in doc and "liquidity drop" in doc
    assert "polyline" in doc                      # the equity chart drew
    assert 'data-theme="dark"' in doc             # dark mode is selected, not an automatic flip


def test_report_survives_an_empty_database(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DATA_DIR", tmp_path)
    monkeypatch.setattr(report, "OUT", tmp_path / "site" / "index.html")
    doc = report.build().read_text()
    assert "Predix" in doc and "Not enough marks yet" in doc
