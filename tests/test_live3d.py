"""The live page must build with no network and no database, and must never present itself as advice."""
from predix import live3d

POOL = {
    "attributes": {
        "address": "PoolAddr", "name": "cat / SOL", "base_token_price_usd": "0.0123", "pool_created_at": "2026-10-25T16:43:15Z",
        "price_change_percentage": {"m5": "0.5", "h1": "-9.678", "h24": "1"}, "volume_usd": {"h24": "3005458.6"},
        "reserve_in_usd": "433098.9", "fdv_usd": "15030440.1", "transactions": {"h1": {"buys": 8, "sells": 5}},
    },
    "relationships": {"base_token": {"data": {"id": "solana_Mint_With_Underscore"}}},
}


def test_pool_row_keeps_the_whole_mint_address():
    row = live3d.pool_row(POOL, {"solana_Mint_With_Underscore": {"symbol": "cat", "name": "a cat"}})
    assert row["addr"] == "Mint_With_Underscore" and row["pool"] == "PoolAddr"
    assert row["sym"] == "cat" and row["h1"] == -9.68 and row["liq"] == 433099 and row["buys"] == 8


def test_info_row_tolerates_a_missing_feed():
    assert live3d.info_row(None) is None
    got = live3d.info_row({"data": {"attributes": {"mint_authority": "no", "holders": {"count": 5}}}})
    assert got["mint"] == "no" and got["holders"] == 5 and got["top10"] is None


def test_page_builds_offline_and_stays_advisory(tmp_path, monkeypatch):
    monkeypatch.setattr(live3d, "verdict", lambda: {})
    snap = dict(t=0, majors={"BTCUSDT": dict(k=[[0, 1, 2, 0.5, 1.5, 10]], depth=[])}, memes=[])
    page = live3d.build(standalone=True, out=tmp_path / "live.html", snap=snap).read_text()
    assert page.startswith("<!doctype html>") and "__DATA__" not in page and "__NOW__" not in page
    assert "cannot place a trade" in page and "connects to no wallet" in page
    low = page.lower()
    assert "private key" not in low and "apikey" not in low and "api_key" not in low
