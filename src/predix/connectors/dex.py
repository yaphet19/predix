"""Memecoin discovery feeds: GeckoTerminal (trending/new pools) and DexScreener (token stats)."""
from __future__ import annotations

from datetime import datetime, timezone

import pandas as pd

from ..core.http import get_json

GT = "https://api.geckoterminal.com/api/v2"
DS = "https://api.dexscreener.com"
NETWORKS = {"solana": "solana", "base": "base", "ethereum": "eth"}

# Quote/base assets that show up in pool feeds but are not memecoins to track.
EXCLUDE = {
    "solana": {"So11111111111111111111111111111111111111112", "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v", "Es9vMFrzaCERmJfrF4H2FYD4KCoNkY11McCdmqe4ru4kK",
               "mSoLzYCxHdYgdzU16g5QSh3i5K3z3KZK7ytfqcJm7So", "J1toso1uCk3RLmjorhTtrVwY9HJ7X8V9yYac6Y7kGCPn", "jupSoLaHXQiZZTSfEWMTRRgpnyFm8f6sZdosWBjx93v",
               "7dHbWXmci3dT8UFYWYZweBLXgycu7Y3iL6trKn1Y7ARj", "3NZ9JMVBmGAqocybic2c7LQCJScmgsAZ6vQqTDzcqmJh", "cbbtcf3aa214zXHbiAZQwf4122FBYbraNdFqgw4iMij"},
    "base": {"0x4200000000000000000000000000000000000006", "0x833589fcd6edb6e08f4c7c32d4f71b54bda02913", "0xd9aaec86b65d86f6a7b5b1b0c42ffa531710b6ca",
             "0xcbb7c0000ab88b473b1f5afd9ef808440eed33bf", "0x50c5725949a6f0c72e6c4a641f24049a917db0cb", "0xfde4c96c8593536e31f229ea8f37b2ada2699bb2"},
    "ethereum": {"0xc02aaa39b223fe8d0a0e5c4f27ead9083c756cc2", "0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48", "0xdac17f958d2ee523a2206206994597c13d831ec7",
                 "0x2260fac5e5542a773aa44fbcfedf7c193bc2c599", "0x6b175474e89094c44da98b954eedeac495271d0f", "0x7f39c581f595b53c5cb19bd0b3f8da6c935e2ca0"},
}


def norm(chain: str, address: str) -> str:
    """Canonical address: lowercase for EVM (case-insensitive), untouched for Solana (case-sensitive)."""
    return address.lower() if chain in ("base", "ethereum") else address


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


def dexscreener_profiles() -> list[dict]:
    """Latest token profiles (projects that paid for a profile). Discovery + a 'promoted' flag."""
    raw = get_json("dexscreener", f"{DS}/token-profiles/latest/v1")
    return [dict(chain=p["chainId"], address=norm(p["chainId"], p["tokenAddress"]), source="ds_profile") for p in raw if p.get("chainId") in ("solana", "base", "ethereum")]


def dexscreener_boosts() -> list[dict]:
    raw = get_json("dexscreener", f"{DS}/token-boosts/latest/v1")
    return [dict(chain=p["chainId"], address=norm(p["chainId"], p["tokenAddress"]), source="ds_boost") for p in raw if p.get("chainId") in ("solana", "base", "ethereum")]


def dexscreener_batch(chain: str, addresses: list[str]) -> pd.DataFrame:
    """Snapshot rows for up to 30 tokens per call (best pair by liquidity per token)."""
    rows = []
    now = datetime.now(timezone.utc)
    for i in range(0, len(addresses), 30):
        chunk = addresses[i:i + 30]
        raw = get_json("dexscreener", f"{DS}/tokens/v1/{chain}/{','.join(chunk)}")
        best: dict[str, dict] = {}
        for p in raw or []:
            a = norm(chain, p["baseToken"]["address"])
            if a not in best or ((p.get("liquidity") or {}).get("usd") or 0) > ((best[a].get("liquidity") or {}).get("usd") or 0):
                best[a] = p
        for a, p in best.items():
            tx, pc, vol = p.get("txns") or {}, p.get("priceChange") or {}, p.get("volume") or {}
            rows.append(dict(
                chain=chain, address=a, collected_at=now, price_usd=float(p.get("priceUsd") or 0),
                liquidity_usd=float((p.get("liquidity") or {}).get("usd") or 0), fdv=float(p.get("fdv") or 0) if p.get("fdv") else None,
                vol_24h=float(vol.get("h24") or 0), vol_1h=float(vol.get("h1") or 0),
                buys_1h=int((tx.get("h1") or {}).get("buys") or 0), sells_1h=int((tx.get("h1") or {}).get("sells") or 0),
                buys_24h=int((tx.get("h24") or {}).get("buys") or 0), sells_24h=int((tx.get("h24") or {}).get("sells") or 0),
                chg_5m=float(pc.get("m5") or 0), chg_1h=float(pc.get("h1") or 0), chg_6h=float(pc.get("h6") or 0), chg_24h=float(pc.get("h24") or 0),
                boosted=bool((p.get("boosts") or {}).get("active")), dex=p.get("dexId"), pair=p.get("pairAddress"),
                _symbol=p["baseToken"].get("symbol"), _name=p["baseToken"].get("name"),
                _pair_created_at=pd.to_datetime(p.get("pairCreatedAt"), unit="ms", utc=True) if p.get("pairCreatedAt") else None,
            ))
    return pd.DataFrame(rows)
