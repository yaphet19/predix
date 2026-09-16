"""Memecoin discovery feeds: GeckoTerminal (trending/new pools) and DexScreener (token stats)."""
from __future__ import annotations

from datetime import datetime, timezone

import pandas as pd

from ..core.http import get_json

GT = "https://api.geckoterminal.com/api/v2"
DS = "https://api.dexscreener.com"
NETWORKS = {"solana": "solana", "base": "base", "ethereum": "eth"}


def _pools_df(raw: dict) -> pd.DataFrame:
    rows = []
    now = datetime.now(timezone.utc)
    for p in raw.get("data", []):
        a = p["attributes"]
        base = p["relationships"]["base_token"]["data"]["id"]  # e.g. "solana_<mint>"
        created = pd.to_datetime(a.get("pool_created_at"), utc=True) if a.get("pool_created_at") else pd.NaT
        pc = a.get("price_change_percentage") or {}
        tx = (a.get("transactions") or {}).get("h24") or {}
        rows.append(dict(
            pool=a.get("address"), name=a.get("name"), base_token=base.split("_", 1)[-1],
            price_usd=float(a.get("base_token_price_usd") or 0),
            liquidity_usd=float(a.get("reserve_in_usd") or 0),
            fdv_usd=float(a.get("fdv_usd") or 0) if a.get("fdv_usd") else None,
            volume_24h=float((a.get("volume_usd") or {}).get("h24") or 0),
            chg_1h=float(pc.get("h1") or 0), chg_24h=float(pc.get("h24") or 0),
            buys_24h=int(tx.get("buys") or 0), sells_24h=int(tx.get("sells") or 0),
            created_at=created, age_h=((now - created).total_seconds() / 3600) if created is not pd.NaT else None,
            collected_at=now,
        ))
    return pd.DataFrame(rows)


def trending_pools(chain: str, page: int = 1) -> pd.DataFrame:
    df = _pools_df(get_json("geckoterminal", f"{GT}/networks/{NETWORKS[chain]}/trending_pools", {"page": page}))
    df["chain"] = chain
    return df


def new_pools(chain: str, page: int = 1) -> pd.DataFrame:
    df = _pools_df(get_json("geckoterminal", f"{GT}/networks/{NETWORKS[chain]}/new_pools", {"page": page}))
    df["chain"] = chain
    return df


def dexscreener_token(chain: str, address: str) -> dict | None:
    """Best pair (highest liquidity) for a token, with txn counts and price changes."""
    raw = get_json("dexscreener", f"{DS}/latest/dex/tokens/{address}")
    pairs = [p for p in (raw.get("pairs") or []) if p.get("chainId") == chain] or (raw.get("pairs") or [])
    if not pairs:
        return None
    p = max(pairs, key=lambda x: (x.get("liquidity") or {}).get("usd") or 0)
    return dict(
        symbol=p["baseToken"]["symbol"], name=p["baseToken"]["name"], dex=p.get("dexId"), pair=p.get("pairAddress"),
        price_usd=float(p.get("priceUsd") or 0), liquidity_usd=float((p.get("liquidity") or {}).get("usd") or 0),
        fdv=p.get("fdv"), market_cap=p.get("marketCap"),
        vol_24h=float((p.get("volume") or {}).get("h24") or 0),
        buys_1h=((p.get("txns") or {}).get("h1") or {}).get("buys", 0), sells_1h=((p.get("txns") or {}).get("h1") or {}).get("sells", 0),
        buys_24h=((p.get("txns") or {}).get("h24") or {}).get("buys", 0), sells_24h=((p.get("txns") or {}).get("h24") or {}).get("sells", 0),
        chg_1h=float((p.get("priceChange") or {}).get("h1") or 0), chg_24h=float((p.get("priceChange") or {}).get("h24") or 0),
        created_at=pd.to_datetime(p.get("pairCreatedAt"), unit="ms", utc=True) if p.get("pairCreatedAt") else None,
        boosted=bool((p.get("boosts") or {}).get("active")), url=p.get("url"),
    )
