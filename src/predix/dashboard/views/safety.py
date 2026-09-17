from __future__ import annotations

import json
from datetime import datetime, timezone

import pandas as pd
import streamlit as st

from predix.connectors import dex
from predix.core import db
from predix.safety.checks import fetch_facts, verdict
from predix.dashboard.ui import card, fmt_usd, page_setup, pill, table

FACT_LABELS = {
    "symbol": "Symbol", "liquidity_usd": "Liquidity (USD)", "holder_count": "Holders", "top1_pct": "Largest wallet %",
    "top10_pct": "Top-10 wallets %", "creator_pct": "Creator wallet %", "lp_locked_pct": "Liquidity locked %",
    "lp_burned_pct": "Liquidity burned %", "sell_tax_pct": "Sell tax %", "buy_tax_pct": "Buy tax %",
    "honeypot": "Honeypot", "mintable": "Mintable", "mint_authority_present": "Mint authority", "freezable": "Freezable",
    "freeze_authority_present": "Freeze authority", "proxy": "Upgradeable proxy", "owner_renounced": "Owner renounced",
    "open_source": "Source verified", "rugcheck_score_norm": "RugCheck score (0-100, lower is safer)",
    "insider_networks": "Insider networks", "honeypot_is_risk": "Honeypot.is risk", "sources": "Sources used",
}


def _run(chain: str, address: str) -> tuple[dict, object]:
    facts = fetch_facts(chain, address)
    v = verdict(facts)
    try:
        db.insert_df("safety_checks", pd.DataFrame([dict(
            chain=chain, address=address, symbol=facts.get("symbol"), verdict=v.verdict, score=float(v.score),
            reasons=" | ".join(v.fails + v.warns), facts=json.dumps(facts, default=str), checked_at=datetime.now(timezone.utc))]))
    except Exception:
        pass
    return facts, v


def _show(chain: str, address: str, facts: dict, v) -> None:
    sym = facts.get("symbol") or "?"
    head = (f"{pill(v.verdict)} &nbsp; <b>{sym}</b> <span class='px-muted'>{chain} · {address}</span>"
            f"<br><b>Safety score {v.score}/100.</b> ")
    if v.verdict == "FAIL":
        head += "This token fails a hard safety rule. The system will mark it AVOID no matter what the price or hype does."
    elif v.verdict == "WARN":
        head += "No hard failure, but there are real risks listed below. Treat as WATCH at most."
    else:
        head += "Passed all hard checks with no significant warnings. That does not make it a good trade; it only means the obvious traps are absent."
    card(head)
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("**Hard failures**")
        st.markdown("\n".join(f"- 🔴 {x}" for x in v.fails) or "_none_")
    with c2:
        st.markdown("**Warnings**")
        st.markdown("\n".join(f"- 🟡 {x}" for x in v.warns) or "_none_")
    with c3:
        st.markdown("**Could not verify**")
        st.markdown("\n".join(f"- ⚪ {x}" for x in v.unknown) or "_none_")
    with st.expander("Raw facts used for this verdict"):
        rows = [(FACT_LABELS.get(k, k), (fmt_usd(val) if k == "liquidity_usd" else (", ".join(val) if isinstance(val, list) and k == "sources" else val)))
                for k, val in facts.items() if k in FACT_LABELS and val is not None]
        st.table(pd.DataFrame(rows, columns=["Fact", "Value"]).astype(str))
        if facts.get("rugcheck_risks"):
            st.markdown("**RugCheck flags:** " + ", ".join(f"{n} ({lvl})" for n, lvl in facts["rugcheck_risks"]))


def render() -> None:
    page_setup("Token Safety Check", "Runs GoPlus, RugCheck (Solana) and Honeypot.is (Base/Ethereum) and applies the project's hard rules. Free, no keys. This is the gate every signal must pass first.")

    tab_one, tab_screen, tab_hist, tab_hold = st.tabs(["Check one token", "Screen the trending feed", "Recent checks", "Holder tracking (Solana)"])

    with tab_one:
        c1, c2, c3 = st.columns([1, 3, 1])
        chain = c1.selectbox("Chain", ["solana", "base", "ethereum"])
        address = c2.text_input("Token address (Solana mint or 0x contract)", placeholder="e.g. DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263")
        go = c3.button("Run check", type="primary", width="stretch")
        if go and address.strip():
            with st.spinner("Querying safety sources…"):
                facts, v = _run(chain, address.strip())
            _show(chain, address.strip(), facts, v)
            try:
                d = dex.dexscreener_token(chain, address.strip())
                if d:
                    st.markdown(f"**DexScreener:** {d['name']} on {d['dex']} · price {fmt_usd(d['price_usd'])} · liquidity {fmt_usd(d['liquidity_usd'])} · "
                                f"24h volume {fmt_usd(d['vol_24h'])} · buys/sells 1h {d['buys_1h']}/{d['sells_1h']} · 24h {d['chg_24h']:+.1f}%"
                                + (" · **paid boost active (promotion, treat as a risk flag)**" if d["boosted"] else "") + f" · [chart]({d['url']})")
            except Exception:
                pass

    with tab_screen:
        st.markdown("Pulls the current trending pools and runs the safety gate on the top *N* by 24h volume. Each token takes 2–3 API calls; keep N small to respect free-tier limits.")
        c1, c2, c3 = st.columns([1, 1, 1])
        chain_s = c1.selectbox("Chain ", ["solana", "base", "ethereum"], key="screen_chain")
        n = c2.slider("Tokens to screen", 3, 15, 6)
        if c3.button("Screen now", type="primary", width="stretch"):
            with st.spinner("Fetching trending pools…"):
                try:
                    tr = dex.trending_pools(chain_s).sort_values("volume_24h", ascending=False).head(n)
                except Exception as e:
                    st.error(f"GeckoTerminal failed: {e}")
                    tr = pd.DataFrame()
            results = []
            prog = st.progress(0.0)
            for i, (_, r) in enumerate(tr.iterrows()):
                facts, v = _run(chain_s, r["base_token"])
                results.append(dict(verdict=v.verdict, score=v.score, name=r["name"], liquidity=r["liquidity_usd"], vol_24h=r["volume_24h"],
                                    age_h=r["age_h"], top_reason=(v.fails or v.warns or ["clean"])[0], address=r["base_token"]))
                prog.progress((i + 1) / max(len(tr), 1))
            if results:
                df = pd.DataFrame(results).sort_values(["verdict", "score"], ascending=[True, False])
                counts = df["verdict"].value_counts()
                st.markdown(f"**{counts.get('FAIL', 0)} FAIL · {counts.get('WARN', 0)} WARN · {counts.get('PASS', 0)} PASS** out of {len(df)} trending tokens.")
                st.dataframe(df, hide_index=True, width="stretch",
                             column_config={"liquidity": st.column_config.NumberColumn(format="$%.0f"),
                                            "vol_24h": st.column_config.NumberColumn(format="$%.0f"),
                                            "age_h": st.column_config.NumberColumn(format="%.0f")})

    with tab_hist:
        h = table("SELECT checked_at, chain, symbol, verdict, score, reasons, address FROM safety_checks ORDER BY checked_at DESC LIMIT 300")
        if h.empty:
            st.info("No checks stored yet. Every check you run on this page is saved here, and the collector will add automatic re-checks (hourly for 72h after discovery).")
        else:
            st.dataframe(h, hide_index=True, width="stretch", height=500)

    with tab_hold:
        st.markdown("Every 15 minutes the collector records who holds each young Solana token (Helius RPC). Pool vaults and other "
                    "program-owned accounts are separated from real wallets, so *top-10 wallets* is not inflated by the liquidity pool itself. "
                    "A rising top-10 share or a single wallet above 30% blocks the rules baseline.")
        h = table("""WITH x AS (SELECT * FROM holder_snapshots QUALIFY row_number() OVER (PARTITION BY chain, address ORDER BY collected_at DESC) = 1),
                          p AS (SELECT chain, address, top10_wallet_pct AS top10_1h_ago FROM holder_snapshots WHERE collected_at < now() - INTERVAL 55 MINUTE
                                QUALIFY row_number() OVER (PARTITION BY chain, address ORDER BY collected_at DESC) = 1)
                     SELECT x.collected_at, COALESCE(t.symbol, x.address) AS symbol, x.top1_wallet_pct AS largest_wallet_pct, x.top10_wallet_pct,
                            x.top10_wallet_pct - p.top10_1h_ago AS top10_chg_1h_pts, x.pool_pct, x.n_wallets_gt_1pct, x.address
                     FROM x LEFT JOIN p USING (chain, address) LEFT JOIN tokens t USING (chain, address) ORDER BY x.collected_at DESC LIMIT 300""")
        if h.empty:
            st.info("No holder snapshots yet. They start as soon as the collector runs with a HELIUS_API_KEY.")
        else:
            st.dataframe(h, hide_index=True, width="stretch", height=500,
                         column_config={c: st.column_config.NumberColumn(format="%.1f") for c in ["largest_wallet_pct", "top10_wallet_pct", "top10_chg_1h_pts", "pool_pct"]})
