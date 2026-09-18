"""Token safety layer. Runs BEFORE any prediction. A FAIL forces AVOID.

Two halves:
  * fetch_facts(): pulls GoPlus / RugCheck / Honeypot.is and normalizes into a flat dict of facts.
  * verdict(): pure function facts -> (PASS|WARN|FAIL, score 0-100, reasons). Unit-tested offline.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from ..core.config import settings
from ..core.http import SourceError, get_json

GOPLUS = "https://api.gopluslabs.io/api/v1"
EVM_CHAIN_IDS = {"ethereum": "1", "base": "8453"}


def _f(x, default=None):
    try:
        return float(x)
    except (TypeError, ValueError):
        return default


def _b(x) -> bool | None:
    if x in (None, ""):
        return None
    return str(x) in ("1", "True", "true")


# ---------------------------------------------------------------- fetch & normalize


# Market types where "locked" is true by construction rather than by anyone's choice. A pump.fun bonding curve
# always reports 100% locked: nobody can pull it because the curve holds it until the token graduates. That is not
# the protection the number sounds like — the money can still leave, it just leaves by graduating rather than by a
# withdrawal. Measured 2026-09-18: a token reading PASS with lp_locked_pct=100 lost 97% of its liquidity in 15
# minutes this way. So record how much of the "locked" figure is merely a bonding curve, rather than pretending
# one number covers both cases.
BONDING_CURVE_MARKETS = ("pump_fun", "pumpfun", "bonk_launchpad", "moonshot", "boop", "believe")


def _rugcheck_lp_locked_pct(rc: dict) -> float | None:
    """Share of this token's liquidity that is locked or burned, 0-100, weighted by how deep each market is.

    RugCheck nests the number as markets[].lp.lpLockedPct (not markets[].lpLockedPct — reading the outer level
    silently returns None for every token, which is what made this look unverifiable). A token routinely has several
    markets: the original bonding curve fully locked and a thin unlocked pool alongside it. Taking the best market
    would call that 100% locked, so weight each market by its base-side USD and report the blended figure; the money
    that can actually be pulled is what matters.
    """
    markets = rc.get("markets") or []
    num = den = 0.0
    fallback = []
    for m in markets:
        lp = m.get("lp") if isinstance(m.get("lp"), dict) else {}
        pct = lp.get("lpLockedPct")
        if pct is None:
            pct = m.get("lpLockedPct")
        if pct is None:
            continue
        pct = min(max(_f(pct, 0), 0.0), 100.0)
        weight = _f(lp.get("baseUSD"), 0) or 0.0
        if weight > 0:
            num += pct * weight
            den += weight
        else:
            fallback.append(pct)
    if den > 0:
        return num / den
    if fallback:
        return max(fallback)            # no USD figures to weight by: fall back to the best market we could read
    top = rc.get("lpLockedPct")
    return _f(top, 0) if top is not None else None


def _rugcheck_bonding_curve_share(rc: dict) -> float | None:
    """Share of this token's market depth, 0-100, that sits in a bonding curve rather than a normal pool."""
    num = den = 0.0
    for m in rc.get("markets") or []:
        lp = m.get("lp") if isinstance(m.get("lp"), dict) else {}
        weight = _f(lp.get("baseUSD"), 0) or 0.0
        if weight <= 0:
            continue
        den += weight
        if str(m.get("marketType") or "").lower() in BONDING_CURVE_MARKETS:
            num += weight
    return None if den <= 0 else 100.0 * num / den


def facts_solana(mint: str) -> dict:
    facts: dict = {"chain": "solana", "address": mint, "sources": []}
    try:
        gp = get_json("goplus", f"{GOPLUS}/solana/token_security", {"contract_addresses": mint})
        r = (gp.get("result") or {}).get(mint) or {}
        if r:
            facts["sources"].append("goplus")
            facts["mintable"] = _b((r.get("mintable") or {}).get("status"))
            facts["freezable"] = _b((r.get("freezable") or {}).get("status"))
            facts["closable"] = _b((r.get("closable") or {}).get("status"))
            facts["balance_mutable"] = _b((r.get("balance_mutable_authority") or {}).get("status"))
            facts["non_transferable"] = _b(r.get("non_transferable"))
            facts["transfer_fee_pct"] = _f((r.get("transfer_fee") or {}).get("current_fee_rate"), 0) * 100 if isinstance(r.get("transfer_fee"), dict) else None
            facts["trusted_token"] = _b(r.get("trusted_token"))
            holders = r.get("holders") or []
            pcts = sorted((_f(h.get("percent"), 0) * 100 for h in holders), reverse=True)
            facts["top10_pct"] = sum(pcts[:10]) if pcts else None
            facts["top1_pct"] = pcts[0] if pcts else None
            facts["holder_count"] = _f(r.get("holder_count"))
            facts["creator_pct"] = max((_f(c.get("malicious_address"), 0) * 0 + _f(c.get("percent"), 0) * 100 for c in (r.get("creators") or [])), default=None)
            dex = r.get("dex") or []
            facts["liquidity_usd"] = sum(_f(d.get("tvl"), 0) for d in dex) or None
            lp_burn = [_f(d.get("burn_percent")) for d in dex if d.get("burn_percent") is not None]
            facts["lp_burned_pct"] = max(lp_burn) if lp_burn else None
    except SourceError as e:
        facts.setdefault("errors", []).append(str(e))
    try:
        rc = get_json("rugcheck", f"https://api.rugcheck.xyz/v1/tokens/{mint}/report")
        facts["sources"].append("rugcheck")
        tok = rc.get("token") or {}
        facts["mint_authority_present"] = tok.get("mintAuthority") is not None
        facts["freeze_authority_present"] = tok.get("freezeAuthority") is not None
        facts["rugcheck_score_norm"] = _f(rc.get("score_normalised"))
        facts["rugcheck_risks"] = [(x.get("name"), x.get("level")) for x in (rc.get("risks") or [])]
        facts["lp_locked_pct"] = _rugcheck_lp_locked_pct(rc)
        facts["lp_bonding_curve_pct"] = _rugcheck_bonding_curve_share(rc)
        th = rc.get("topHolders") or []
        if th and facts.get("top10_pct") is None:
            pcts = sorted((_f(h.get("pct"), 0) for h in th), reverse=True)
            facts["top10_pct"] = sum(pcts[:10])
            facts["top1_pct"] = pcts[0]
        facts["insider_networks"] = len(rc.get("insiderNetworks") or [])
        facts["liquidity_usd"] = facts.get("liquidity_usd") or _f(rc.get("totalMarketLiquidity"))
        facts["symbol"] = (rc.get("tokenMeta") or {}).get("symbol")
        facts["mutable_metadata"] = _b((rc.get("tokenMeta") or {}).get("mutable"))
        facts["rugged_flag"] = bool(rc.get("rugged"))
    except SourceError as e:
        facts.setdefault("errors", []).append(str(e))
    return facts


def facts_evm(chain: str, address: str) -> dict:
    cid = EVM_CHAIN_IDS[chain]
    addr = address.lower()
    facts: dict = {"chain": chain, "address": address, "sources": []}
    try:
        gp = get_json("goplus", f"{GOPLUS}/token_security/{cid}", {"contract_addresses": addr})
        r = (gp.get("result") or {}).get(addr) or {}
        if r:
            facts["sources"].append("goplus")
            facts["symbol"] = r.get("token_symbol")
            facts["honeypot"] = _b(r.get("is_honeypot"))
            facts["buy_tax_pct"] = (_f(r.get("buy_tax")) or 0) * 100
            facts["sell_tax_pct"] = (_f(r.get("sell_tax")) or 0) * 100
            facts["mintable"] = _b(r.get("is_mintable"))
            facts["proxy"] = _b(r.get("is_proxy"))
            facts["open_source"] = _b(r.get("is_open_source"))
            facts["hidden_owner"] = _b(r.get("hidden_owner"))
            facts["can_take_back_ownership"] = _b(r.get("can_take_back_ownership"))
            facts["owner_change_balance"] = _b(r.get("owner_change_balance"))
            facts["transfer_pausable"] = _b(r.get("transfer_pausable"))
            facts["cannot_sell_all"] = _b(r.get("cannot_sell_all"))
            facts["blacklist"] = _b(r.get("is_blacklisted"))
            facts["selfdestruct"] = _b(r.get("selfdestruct"))
            facts["owner_renounced"] = (r.get("owner_address") or "").lower() in ("", "0x0000000000000000000000000000000000000000", "0x000000000000000000000000000000000000dead")
            facts["holder_count"] = _f(r.get("holder_count"))
            facts["creator_pct"] = (_f(r.get("creator_percent")) or 0) * 100
            holders = r.get("holders") or []
            pcts = sorted((_f(h.get("percent"), 0) * 100 for h in holders if not _b(h.get("is_contract"))), reverse=True)
            facts["top10_pct"] = sum(pcts[:10]) if pcts else None
            facts["top1_pct"] = pcts[0] if pcts else None
            dex = r.get("dex") or []
            facts["liquidity_usd"] = sum(_f(d.get("liquidity"), 0) for d in dex) or None
            # Concentrated-liquidity pools (Uniswap V3/V4) have no classic lockable LP token; GoPlus reports
            # per-position NFTs there. Only judge lock status when most liquidity sits in V2-style pools.
            v2_liq = sum(_f(d.get("liquidity"), 0) for d in dex if "V2" in str(d.get("liquidity_type", "")))
            facts["lp_lock_applicable"] = (facts["liquidity_usd"] or 0) > 0 and v2_liq / (facts["liquidity_usd"] or 1) >= 0.5
            lph = r.get("lp_holders") or []
            if facts["lp_lock_applicable"]:
                locked = sum(_f(h.get("percent"), 0) * 100 for h in lph if _b(h.get("is_locked")))
                facts["lp_locked_pct"] = locked if lph else None
                facts["lp_top1_unlocked_pct"] = max((_f(h.get("percent"), 0) * 100 for h in lph if not _b(h.get("is_locked"))), default=0)
            else:
                facts["lp_locked_pct"] = None
                facts["lp_lock_note"] = "Liquidity is mostly in concentrated (V3/V4) pools; lock status is not meaningful there."
    except SourceError as e:
        facts.setdefault("errors", []).append(str(e))
    try:
        hp = get_json("honeypot_is", "https://api.honeypot.is/v2/IsHoneypot", {"address": address, "chainID": cid})
        facts["sources"].append("honeypot.is")
        hr = hp.get("honeypotResult") or {}
        if "isHoneypot" in hr:
            facts["honeypot"] = bool(hr["isHoneypot"]) or bool(facts.get("honeypot"))
        sim = hp.get("simulationResult") or {}
        if sim:
            facts["sell_tax_pct"] = max(facts.get("sell_tax_pct") or 0, _f(sim.get("sellTax"), 0))
            facts["buy_tax_pct"] = max(facts.get("buy_tax_pct") or 0, _f(sim.get("buyTax"), 0))
        facts["honeypot_is_risk"] = (hp.get("summary") or {}).get("risk")
        facts["symbol"] = facts.get("symbol") or (hp.get("token") or {}).get("symbol")
    except SourceError as e:
        facts.setdefault("errors", []).append(str(e))
    return facts


def fetch_facts(chain: str, address: str) -> dict:
    return facts_solana(address) if chain == "solana" else facts_evm(chain, address)


# ---------------------------------------------------------------- verdict (pure)

@dataclass
class Verdict:
    verdict: str            # PASS | WARN | FAIL
    score: int              # 0 (worst) .. 100 (best)
    fails: list[str] = field(default_factory=list)
    warns: list[str] = field(default_factory=list)
    unknown: list[str] = field(default_factory=list)


def verdict(f: dict, cfg: dict | None = None) -> Verdict:
    """Deterministic rules from docs/03_RISK_RULES.md and config/settings.yaml. No ML here."""
    c = (cfg or settings())["safety_fail_if"]
    fails: list[str] = []
    warns: list[str] = []
    unknown: list[str] = []
    score = 100

    if not f.get("sources"):
        return Verdict("FAIL", 0, ["No safety source responded; cannot verify the token."])

    if f.get("honeypot"):
        fails.append("Honeypot: simulation shows you could buy but not sell.")
    if f.get("rugged_flag"):
        fails.append("RugCheck marks this token as already rugged.")
    if f.get("non_transferable"):
        fails.append("Token is non-transferable.")
    st = f.get("sell_tax_pct")
    if st is not None and st > c["sell_tax_pct_gt"]:
        fails.append(f"Sell tax {st:.0f}% exceeds {c['sell_tax_pct_gt']}%.")
    elif st is not None and st > 3:
        warns.append(f"Sell tax {st:.0f}%."); score -= 10
    if c["mint_or_freeze_authority"]:
        if f.get("mintable") or f.get("mint_authority_present"):
            fails.append("Mint authority active: the creator can print unlimited new tokens.")
        if f.get("freezable") or f.get("freeze_authority_present"):
            fails.append("Freeze authority active: the creator can freeze your wallet's tokens.")
    if f.get("balance_mutable"):
        fails.append("Creator can change wallet balances directly.")
    if f.get("closable"):
        fails.append("Token account can be closed by the creator.")
    if f.get("cannot_sell_all"):
        fails.append("Contract prevents selling your full balance.")
    if f.get("owner_change_balance"):
        fails.append("Owner can modify balances.")
    top10 = f.get("top10_pct")
    if top10 is None:
        unknown.append("Top-10 holder concentration unknown.")
    elif top10 > c["top10_holders_pct_gt"]:
        fails.append(f"Top 10 wallets hold {top10:.0f}% of supply (limit {c['top10_holders_pct_gt']}%).")
    elif top10 > 40:
        warns.append(f"Top 10 wallets hold {top10:.0f}% of supply."); score -= 15
    top1 = f.get("top1_pct")
    lp_locked = f.get("lp_locked_pct")
    lp_burned = f.get("lp_burned_pct")
    lp_secured = max(lp_locked or 0, lp_burned or 0)
    if top1 is not None and top1 > c["single_wallet_pct_gt_with_unlocked_lp"] and lp_secured < 50:
        fails.append(f"One wallet holds {top1:.0f}% and liquidity is not locked or burned.")
    if lp_locked is None and lp_burned is None:
        unknown.append(f.get("lp_lock_note") or "Liquidity lock/burn status unknown."); score -= 10
    elif lp_secured < 50:
        warns.append(f"Only {lp_secured:.0f}% of liquidity is locked or burned; the rest can be pulled at any time."); score -= 20
    if f.get("lp_top1_unlocked_pct", 0) > 50:
        warns.append("A single wallet controls most of the unlocked liquidity."); score -= 15
    liq = f.get("liquidity_usd")
    if liq is None:
        unknown.append("Liquidity depth unknown.")
    elif liq < 10_000:
        fails.append(f"Liquidity is only ${liq:,.0f}; even tiny trades move price and exits are unreliable.")
    elif liq < 25_000:
        warns.append(f"Thin liquidity (${liq:,.0f})."); score -= 15
    if f.get("proxy") and not f.get("owner_renounced"):
        warns.append("Upgradeable (proxy) contract with an active owner: rules can change after you buy."); score -= 20
    if f.get("hidden_owner"):
        warns.append("Hidden owner detected."); score -= 15
    if f.get("can_take_back_ownership"):
        warns.append("Ownership can be taken back after renouncing."); score -= 15
    if f.get("transfer_pausable"):
        warns.append("Transfers can be paused by the owner."); score -= 15
    if f.get("blacklist"):
        warns.append("Contract has a blacklist function."); score -= 10
    if f.get("open_source") is False:
        warns.append("Contract source is not verified."); score -= 15
    if (f.get("creator_pct") or 0) > 10:
        warns.append(f"Creator wallet holds {f['creator_pct']:.0f}% of supply."); score -= 10
    if f.get("mutable_metadata"):
        warns.append("Token name/logo can be changed by the owner (common, low severity)."); score -= 3
    if (f.get("insider_networks") or 0) > 0:
        warns.append(f"RugCheck found {f['insider_networks']} insider wallet network(s)."); score -= 15
    hc = f.get("holder_count")
    if hc is not None and hc < 100:
        warns.append(f"Only {int(hc)} holders."); score -= 10
    for name, level in f.get("rugcheck_risks") or []:
        if level == "danger" and not any(name.lower()[:10] in x.lower() for x in fails):
            warns.append(f"RugCheck danger flag: {name}."); score -= 10
    if f.get("errors"):
        unknown.append("Some safety sources failed: " + "; ".join(f["errors"]))
        score -= 5

    if fails:
        return Verdict("FAIL", 0, fails, warns, unknown)
    score = max(0, min(100, score))
    return Verdict("WARN" if (warns or score < 70) else "PASS", score, fails, warns, unknown)
