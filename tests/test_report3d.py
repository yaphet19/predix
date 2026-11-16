"""The 3D page must build from an empty book and from a real one, and never ship an unfilled placeholder."""
import json
import re

import pandas as pd

from predix import report3d
from predix.core import db


def _payload(text: str) -> dict:
    return json.loads(re.search(r'<script type="application/json" id="px-data">(.*?)</script>', text, re.S).group(1))


def test_builds_with_an_empty_book(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DATA_DIR", tmp_path)
    text = report3d.build(out=tmp_path / "3d.html").read_text()
    assert "__" not in re.sub(r"<script.*?</script>", "", text, flags=re.S)   # every placeholder was filled
    assert _payload(text)["ts"] == []
    assert "no marks yet" in text


def test_figures_on_the_page_match_the_book(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DATA_DIR", tmp_path)
    ts = pd.date_range("2026-01-01", periods=3, freq="1D")
    rows = [dict(ts=t, strategy=s, equity=e) for s, vals in
            (("memecoin_rules", (10000.0, 9000.0, 8000.0)), ("hold_btc", (9990.0, 10000.0, 9000.0)))
            for t, e in zip(ts, vals)]
    db.insert_df("paper_equity", pd.DataFrame(rows))
    db.insert_df("paper_trades", pd.DataFrame([dict(
        trade_id="t1", module="memecoin", symbol="<b>X</b>", chain="solana", side="long", qty=1.0, entry_price=1.0,
        entry_time=ts[0], exit_price=0.5, exit_time=ts[1], fees_usd=0.0, slippage_usd=0.0, pnl_usd=-50.0,
        exit_reason="liquidity_drop", signal_id="s1")]))

    text = report3d.build(out=tmp_path / "3d.html").read_text()
    d = _payload(text)
    assert [s["key"] for s in d["series"]] == ["memecoin_rules", "hold_btc"]
    assert d["series"][0]["last"] == 8000.0 and round(d["series"][0]["ret"], 4) == -0.2
    assert d["n"] == 1 and d["wins"] == 0 and d["net"] == -50.0
    # The sentence a reader acts on has to say the same thing as the numbers: -20% against -10%, 10 points worse.
    assert "lost 20.0%" in text and "lost 10.0%" in text and "10.0 points worse" in text
    # A token symbol is attacker-controlled text; it travels as JSON data and is never written into the markup.
    assert "<b>X</b>" not in re.sub(r'<script type="application/json".*?</script>', "", text, flags=re.S)
