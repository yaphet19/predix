"""Helius (Solana RPC) holder snapshots. Free tier: ~1M credits/month, standard RPC calls cost 1 credit.

Why: top-holder concentration and its change over time is the highest-value memecoin feature we could not get from the
DEX feeds. GoPlus/RugCheck give a one-off holder list at check time; this job records it every 15 minutes for young tokens.

Pool vaults (Raydium, pump.fun bonding curves, Meteora, Orca...) are token accounts owned by a program-derived address,
not by a wallet. We separate them so "top-10 wallets" is not dominated by the liquidity pool itself:
a wallet is an account owned by the System Program; anything else is treated as pool/program-owned.
"""
from __future__ import annotations

from datetime import datetime, timezone

from ..core.config import key
from ..core.http import SourceError, post_json

SYSTEM_PROGRAM = "11111111111111111111111111111111"


def _url() -> str:
    k = key("HELIUS_API_KEY")
    if not k:
        raise SourceError("helius: HELIUS_API_KEY not set")
    return f"https://mainnet.helius-rpc.com/?api-key={k}"


def rpc(method: str, params: list):
    r = post_json("helius", _url(), {"jsonrpc": "2.0", "id": 1, "method": method, "params": params})
    if "error" in r:
        raise SourceError(f"helius {method}: {r['error'].get('message', r['error'])}")
    return r["result"]


def token_supply(mint: str) -> float:
    return float(rpc("getTokenSupply", [mint])["value"]["uiAmount"] or 0.0)


def largest_accounts(mint: str) -> list[dict]:
    """Top 20 token accounts: [{address, uiAmount}] sorted desc."""
    v = rpc("getTokenLargestAccounts", [mint])["value"]
    return [dict(address=a["address"], amount=float(a.get("uiAmount") or 0.0)) for a in v]


def account_owners(addresses: list[str]) -> dict[str, tuple[str, str]]:
    """For each token account: (wallet owner, program that owns that wallet account)."""
    if not addresses:
        return {}
    out: dict[str, tuple[str, str]] = {}
    infos = rpc("getMultipleAccounts", [addresses, {"encoding": "jsonParsed"}])["value"]
    owners = []
    for addr, info in zip(addresses, infos):
        try:
            owners.append((addr, info["data"]["parsed"]["info"]["owner"]))
        except (KeyError, TypeError):
            owners.append((addr, None))
    wallets = [o for _, o in owners if o]
    prog = {}
    if wallets:
        winfo = rpc("getMultipleAccounts", [wallets, {"encoding": "base64"}])["value"]
        # an address that has no account record yet is still a plain wallet (owned by the system program by definition)
        prog = {w: (i["owner"] if i else SYSTEM_PROGRAM) for w, i in zip(wallets, winfo)}
    for addr, o in owners:
        out[addr] = (o, prog.get(o)) if o else (None, None)
    return out


def summarize(supply: float, accounts: list[dict], owners: dict[str, tuple[str, str]]) -> dict:
    """Pure function (tested): split the top accounts into wallets vs pool/program-owned and compute concentration."""
    wallets, pool = [], 0.0
    for a in accounts:
        owner, prog = owners.get(a["address"], (None, None))
        if prog == SYSTEM_PROGRAM:
            wallets.append(a["amount"])
        else:
            pool += a["amount"]
    wallets.sort(reverse=True)
    pct = (lambda x: 100.0 * x / supply) if supply > 0 else (lambda x: None)
    return dict(
        supply=supply, top1_wallet_pct=pct(wallets[0]) if wallets else 0.0, top10_wallet_pct=pct(sum(wallets[:10])),
        top20_wallet_pct=pct(sum(wallets[:20])), pool_pct=pct(pool),
        n_wallets_gt_1pct=int(sum(1 for w in wallets if supply > 0 and w / supply > 0.01)), n_accounts=len(accounts),
    )


def holder_snapshot(mint: str) -> dict:
    """4 RPC credits per token."""
    supply = token_supply(mint)
    acc = largest_accounts(mint)
    owners = account_owners([a["address"] for a in acc])
    return dict(chain="solana", address=mint, collected_at=datetime.now(timezone.utc), **summarize(supply, acc, owners), source="helius")
