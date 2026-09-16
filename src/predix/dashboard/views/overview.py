from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from predix.connectors import dex, markets
from predix.dashboard.ui import banner, fmt_pct, fmt_usd, page_setup, table


@st.cache_data(ttl=300, show_spinner=False)
def _majors() -> pd.DataFrame:
    rows, hist = [], {}
    for s in markets.MAJORS:
        try:
            d = markets.coinbase_daily(s, 120)
        except Exception:
            continue
        hist[s] = d
        c = d["close"]
        rows.append(dict(
            Asset=s, Price=c.iloc[-1],
            **{"24h": (c.iloc[-1] / c.iloc[-2] - 1) * 100 if len(c) > 1 else None,
               "7d": (c.iloc[-1] / c.iloc[-8] - 1) * 100 if len(c) > 8 else None,
               "30d": (c.iloc[-1] / c.iloc[-31] - 1) * 100 if len(c) > 31 else None,
               "90d": (c.iloc[-1] / c.iloc[-91] - 1) * 100 if len(c) > 91 else None,
               "Vol 30d (ann.)": c.pct_change().tail(30).std() * (365 ** 0.5) * 100,
               "From 90d high": (c.iloc[-1] / c.tail(90).max() - 1) * 100,
               "Volume 24h": d["volume"].iloc[-1] * c.iloc[-1]},
        ))
    return pd.DataFrame(rows), hist


@st.cache_data(ttl=600, show_spinner=False)
def _fng() -> pd.DataFrame:
    return markets.fear_greed(90)


@st.cache_data(ttl=300, show_spinner=False)
def _deriv() -> pd.DataFrame:
    rows = []
    for inst in ["BTC-USDT-SWAP", "ETH-USDT-SWAP", "SOL-USDT-SWAP"]:
        try:
            f = markets.okx_funding(inst)
            oi = markets.okx_open_interest(inst)
            rows.append(dict(Contract=inst.replace("-USDT-SWAP", ""), **{"Funding (8h)": f["funding_rate"] * 100,
                             "Annualized": f["funding_rate"] * 3 * 365 * 100, "Open interest (coins)": oi["oi_ccy"]}))
        except Exception as e:
            rows.append(dict(Contract=inst, **{"Funding (8h)": None, "Annualized": None, "Open interest (coins)": None}))
    return pd.DataFrame(rows)


@st.cache_data(ttl=180, show_spinner=False)
def _trending() -> pd.DataFrame:
    frames = []
    for ch in ["solana", "base", "ethereum"]:
        try:
            frames.append(dex.trending_pools(ch))
        except Exception:
            pass
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def render() -> None:
    page_setup("Market Overview", "Live, keyless public data. Refreshes every few minutes. Nothing here is a recommendation.")

    with st.spinner("Loading market data…"):
        majors, hist = _majors()
        fng = _fng()

    if majors.empty or "BTC" not in hist:
        st.error("Could not load market data from Coinbase. Check the Data Source Health page.")
        return

    reg = markets.regime(hist["BTC"], int(fng["value"].iloc[-1]))
    color = {"RISK-ON": "#2ECC71", "RISK-OFF": "#E74C3C", "MIXED": "#F1C40F"}[reg["label"]]
    banner(f'<b>Market regime: <span style="color:{color}">{reg["label"]}</span></b> · '
           f'BTC 7d {fmt_pct(reg["btc_7d"]*100)} · 30d {fmt_pct(reg["btc_30d"]*100)} · '
           f'Fear &amp; Greed {reg["fng"]} ({fng["value_classification"].iloc[-1]})<br>'
           f'<span class="px-muted">{reg["note"]}</span>')

    status = table("""SELECT (SELECT COUNT(*) FROM tokens) AS tokens, (SELECT COUNT(*) FROM tokens WHERE first_seen_at > now() - INTERVAL 24 HOUR) AS tokens_24h,
                             (SELECT COUNT(DISTINCT chain || address) FROM safety_checks) AS checked, (SELECT COUNT(*) FROM safety_checks WHERE verdict='FAIL') AS fails,
                             (SELECT MAX(collected_at) FROM token_snapshots) AS last_snap, (SELECT COUNT(*) FROM signals WHERE expires_at > now()) AS live_signals,
                             (SELECT COUNT(*) FROM paper_trades) AS paper_trades""")
    if not status.empty:
        r = status.iloc[0]
        last = pd.Timestamp(r["last_snap"]) if pd.notna(r["last_snap"]) else None
        age = f"{(pd.Timestamp.utcnow().tz_localize(None) - last.tz_localize(None)).total_seconds()/60:.0f} min ago" if last is not None else "never"
        s1, s2, s3, s4, s5 = st.columns(5)
        s1.metric("Tokens in universe", int(r["tokens"]), f"+{int(r['tokens_24h'])} in 24h", delta_color="off")
        s2.metric("Safety-checked", int(r["checked"]), f"{int(r['fails'])} FAIL verdicts", delta_color="off")
        s3.metric("Last collector snapshot", age, help="If this is more than ~10 minutes, `predix run` is not running.")
        s4.metric("Live signals", int(r["live_signals"]))
        s5.metric("Paper trades so far", int(r["paper_trades"]))

    c1, c2, c3, c4 = st.columns(4)
    btc, eth, sol = (majors.set_index("Asset").loc[s] for s in ["BTC", "ETH", "SOL"])
    c1.metric("BTC", fmt_usd(btc["Price"]), fmt_pct(btc["24h"]))
    c2.metric("ETH", fmt_usd(eth["Price"]), fmt_pct(eth["24h"]))
    c3.metric("SOL", fmt_usd(sol["Price"]), fmt_pct(sol["24h"]))
    c4.metric("Fear & Greed", int(fng["value"].iloc[-1]), int(fng["value"].iloc[-1]) - int(fng["value"].iloc[-2]),
              help="0 = extreme fear, 100 = extreme greed. Source: alternative.me")

    left, right = st.columns([3, 2])
    with left:
        st.subheader("BTC, ETH, SOL — 90 days, rebased to 100")
        fig = go.Figure()
        for s, col in [("BTC", "#F7931A"), ("ETH", "#8C8CFF"), ("SOL", "#14F195")]:
            d = hist[s].tail(90)
            fig.add_trace(go.Scatter(x=d["ts"], y=d["close"] / d["close"].iloc[0] * 100, name=s, line=dict(color=col, width=2)))
        fig.update_layout(height=320, margin=dict(l=10, r=10, t=10, b=10), legend=dict(orientation="h"),
                          template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, width="stretch")
    with right:
        st.subheader("Fear & Greed — 90 days")
        fig = go.Figure(go.Scatter(x=fng["ts"], y=fng["value"], fill="tozeroy", line=dict(color="#4F8CFF")))
        fig.add_hrect(y0=75, y1=100, fillcolor="#E74C3C", opacity=0.08, line_width=0)
        fig.add_hrect(y0=0, y1=25, fillcolor="#2ECC71", opacity=0.08, line_width=0)
        fig.update_layout(height=320, margin=dict(l=10, r=10, t=10, b=10), yaxis=dict(range=[0, 100]),
                          template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, width="stretch")

    st.subheader("Major assets (Coinbase spot)")
    show = majors.copy()
    st.dataframe(
        show, hide_index=True, width="stretch",
        column_config={
            "Price": st.column_config.NumberColumn(format="$%.2f"),
            "24h": st.column_config.NumberColumn(format="%+.1f%%"), "7d": st.column_config.NumberColumn(format="%+.1f%%"),
            "30d": st.column_config.NumberColumn(format="%+.1f%%"), "90d": st.column_config.NumberColumn(format="%+.1f%%"),
            "Vol 30d (ann.)": st.column_config.NumberColumn(format="%.0f%%", help="Annualized volatility of daily returns. Higher = wilder."),
            "From 90d high": st.column_config.NumberColumn(format="%+.1f%%"),
            "Volume 24h": st.column_config.NumberColumn(format="$%.0f"),
        },
    )

    st.subheader("Perpetual futures (OKX)")
    st.caption("Funding is what long positions pay shorts every 8 hours. Very positive funding means longs are crowded, which historically raises the odds of a sharp pullback.")
    st.dataframe(_deriv(), hide_index=True, width="stretch",
                 column_config={"Funding (8h)": st.column_config.NumberColumn(format="%.4f%%"),
                                "Annualized": st.column_config.NumberColumn(format="%.1f%%"),
                                "Open interest (coins)": st.column_config.NumberColumn(format="%.0f")})

    st.subheader("Memecoin discovery feed — trending pools (GeckoTerminal)")
    st.caption("Raw feed, NOT filtered for safety. Run any of these through the Token Safety Check page before forming an opinion. "
               "The system's own signals will only ever come from tokens that pass that check first.")
    tr = _trending()
    if tr.empty:
        st.warning("GeckoTerminal did not respond.")
    else:
        tr = tr.sort_values("volume_24h", ascending=False)
        st.dataframe(
            tr[["chain", "name", "base_token", "price_usd", "liquidity_usd", "volume_24h", "chg_1h", "chg_24h", "buys_24h", "sells_24h", "age_h"]],
            hide_index=True, width="stretch", height=420,
            column_config={
                "base_token": st.column_config.TextColumn("token address"),
                "price_usd": st.column_config.NumberColumn("price", format="$%.8g"),
                "liquidity_usd": st.column_config.NumberColumn("liquidity", format="$%.0f", help="Total value in the trading pool. Under ~$25k means even small trades move price a lot."),
                "volume_24h": st.column_config.NumberColumn("volume 24h", format="$%.0f"),
                "chg_1h": st.column_config.NumberColumn("1h", format="%+.1f%%"), "chg_24h": st.column_config.NumberColumn("24h", format="%+.1f%%"),
                "age_h": st.column_config.NumberColumn("age (h)", format="%.0f"),
            },
        )
