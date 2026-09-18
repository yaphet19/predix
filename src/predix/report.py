"""`predix report` — a self-contained HTML status page.

Why this exists alongside the Streamlit dashboard: Streamlit needs a running Python server, so it cannot be hosted as
a static file. This page is one HTML file with no external requests, so any static host (GitHub Pages, Cloudflare
Pages, an object store, or just opening the file) serves it, and the cloud collector can republish it every cycle.

It is a read-only summary, not a replacement: the Streamlit dashboard keeps the interactive pages (run a safety check
on any address, screen the trending feed, reliability plots).
"""
from __future__ import annotations

import html
import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from .core import db
from .core.config import ROOT, settings

OUT = ROOT / "data" / "site" / "index.html"

# Categorical slots 1-4 from the validated palette (light / dark). Lines use the adjacent pairlist, which these clear.
SERIES = {
    "memecoin_rules": ("Memecoin rules", "#2a78d6", "#3987e5"),
    "system_majors": ("Majors system", "#eb6834", "#d95926"),
    "hold_btc": ("Hold BTC", "#1baf7a", "#199e70"),
    "ew_top10": ("Equal-weight top 10", "#eda100", "#c98500"),
}
ORDER = ["memecoin_rules", "system_majors", "hold_btc", "ew_top10"]


def _e(x) -> str:
    return html.escape("" if x is None else str(x))


def _q(sql: str, params: list | None = None) -> pd.DataFrame:
    try:
        return db.query(sql, params or [])
    except Exception:
        return pd.DataFrame()


# ---------------------------------------------------------------- data


def _equity() -> tuple[pd.DataFrame, dict]:
    eq = _q("SELECT ts, strategy, equity FROM paper_equity ORDER BY ts")
    if eq.empty:
        return eq, {}
    wide = eq.pivot_table(index="ts", columns="strategy", values="equity").sort_index().ffill().bfill()
    last = {s: float(wide[s].iloc[-1]) for s in wide.columns}
    return wide, last


def _trade_stats() -> dict:
    t = _q("SELECT pnl_usd, exit_reason FROM paper_trades WHERE module='memecoin' AND exit_time IS NOT NULL")
    if t.empty:
        return dict(n=0)
    wins, losses = t[t["pnl_usd"] > 0], t[t["pnl_usd"] <= 0]
    gross_win, gross_loss = float(wins["pnl_usd"].sum()), float(-losses["pnl_usd"].sum())
    return dict(
        n=len(t), win_rate=100.0 * len(wins) / len(t), net=float(t["pnl_usd"].sum()),
        avg_win=float(wins["pnl_usd"].mean()) if len(wins) else 0.0,
        avg_loss=float(losses["pnl_usd"].mean()) if len(losses) else 0.0,
        profit_factor=(gross_win / gross_loss) if gross_loss > 0 else None,
        worst=float(t["pnl_usd"].min()), best=float(t["pnl_usd"].max()),
        by_reason=t.groupby("exit_reason")["pnl_usd"].agg(["count", "sum"]).sort_values("count", ascending=False),
    )


def _collection() -> dict:
    row = _q("""SELECT (SELECT COUNT(*) FROM tokens) AS tokens,
                       (SELECT COUNT(*) FROM token_snapshots) AS snaps,
                       (SELECT COUNT(*) FROM safety_checks) AS checks,
                       (SELECT COUNT(*) FROM holder_snapshots) AS holders,
                       (SELECT MAX(collected_at) FROM token_snapshots) AS last_snap,
                       (SELECT MIN(first_seen_at) FROM tokens) AS since""")
    return {} if row.empty else row.iloc[0].to_dict()


def _safety_mix() -> pd.DataFrame:
    return _q("""WITH last AS (SELECT chain, address, ARG_MAX(verdict, checked_at) AS v FROM safety_checks
                               WHERE checked_at > now() - INTERVAL 24 HOUR GROUP BY chain, address)
                 SELECT v AS verdict, COUNT(*) AS n FROM last GROUP BY v ORDER BY n DESC""")


def _watchlist() -> pd.DataFrame:
    """Candidates first, then WATCH, and only a few AVOIDs: a page of AVOID rows tells the reader nothing."""
    return _q("""SELECT symbol, chain, action, reasons, zero_risk_line, max_position_pct, address FROM (
                     SELECT *, CASE WHEN reasons LIKE 'RULES-BASELINE%' THEN 0
                                    WHEN action = 'WATCH' THEN 1 ELSE 2 END AS rank,
                            row_number() OVER (PARTITION BY action ORDER BY created_at DESC) AS per_action
                     FROM signals WHERE module='memecoin' AND expires_at > now()
                     QUALIFY row_number() OVER (PARTITION BY COALESCE(symbol, address) ORDER BY created_at DESC) = 1)
                 WHERE rank < 2 OR per_action <= 3
                 ORDER BY rank, symbol LIMIT 12""")


def _holders() -> pd.DataFrame:
    """Most recent snapshots, not the most concentrated: sorting by concentration returns a wall of identical 100% rows."""
    return _q("""WITH x AS (SELECT * FROM holder_snapshots QUALIFY row_number() OVER (PARTITION BY address ORDER BY collected_at DESC) = 1)
                 SELECT COALESCE(t.symbol, substr(x.address, 1, 8)) AS symbol, x.top1_wallet_pct, x.top10_wallet_pct,
                        x.pool_pct, x.n_wallets_gt_1pct
                 FROM x LEFT JOIN tokens t USING (chain, address)
                 WHERE x.collected_at > now() - INTERVAL 3 HOUR AND x.top10_wallet_pct IS NOT NULL
                 ORDER BY x.collected_at DESC LIMIT 10""")


def _holder_spread() -> dict:
    r = _q("""WITH x AS (SELECT * FROM holder_snapshots WHERE collected_at > now() - INTERVAL 3 HOUR
                         QUALIFY row_number() OVER (PARTITION BY address ORDER BY collected_at DESC) = 1)
              SELECT COUNT(*) AS n, MEDIAN(top10_wallet_pct) AS med,
                     SUM(CASE WHEN top10_wallet_pct < 40 THEN 1 ELSE 0 END) AS under40
              FROM x WHERE top10_wallet_pct IS NOT NULL""")
    return {} if r.empty else r.iloc[0].to_dict()


def _health() -> pd.DataFrame:
    return _q("""SELECT source, ROUND(100.0 * AVG(CASE WHEN ok THEN 1 ELSE 0 END)) AS pct, COUNT(*) AS n
                 FROM source_health WHERE checked_at > now() - INTERVAL 3 HOUR GROUP BY source ORDER BY pct, source""")


def _majors_verdict() -> dict:
    m = _q("""SELECT model_version, metric, value FROM model_metrics
              WHERE module='majors' AND fold_end IS NULL AND metric IN ('auc', 'precision', 'base_rate')""")
    if m.empty:
        return {}
    best = m[m["metric"] == "auc"].sort_values("value", ascending=False)
    return dict(best_auc=float(best.iloc[0]["value"]), best_model=str(best.iloc[0]["model_version"])) if len(best) else {}


# ---------------------------------------------------------------- chart


def _sparkline(wide: pd.DataFrame) -> str:
    """Inline SVG equity chart. Direct labels on every series (the light-mode contrast relief rule) plus a table below."""
    if wide.empty or len(wide) < 2:
        return '<p class="muted">Not enough marks yet — the paper book starts logging equity every 15 minutes.</p>'
    cols = [c for c in ORDER if c in wide.columns]
    W, H, PAD_L, PAD_R, PAD_T, PAD_B = 920, 300, 54, 132, 16, 34
    lo = min(float(wide[c].min()) for c in cols)
    hi = max(float(wide[c].max()) for c in cols)
    span = max(hi - lo, 1e-9)
    lo, hi = lo - span * 0.08, hi + span * 0.08
    n = len(wide)

    def x(i: int) -> float:
        return PAD_L + (W - PAD_L - PAD_R) * (i / max(n - 1, 1))

    def y(v: float) -> float:
        return PAD_T + (H - PAD_T - PAD_B) * (1 - (v - lo) / (hi - lo))

    parts: list[str] = []
    # gridlines + y labels
    for frac in (0, 0.25, 0.5, 0.75, 1):
        v = lo + (hi - lo) * frac
        yy = y(v)
        parts.append(f'<line class="grid" x1="{PAD_L}" y1="{yy:.1f}" x2="{W - PAD_R}" y2="{yy:.1f}"/>')
        parts.append(f'<text class="axis" x="{PAD_L - 8}" y="{yy + 4:.1f}" text-anchor="end">${v:,.0f}</text>')
    # start baseline
    yb = y(10_000.0)
    if PAD_T <= yb <= H - PAD_B:
        parts.append(f'<line class="baseline" x1="{PAD_L}" y1="{yb:.1f}" x2="{W - PAD_R}" y2="{yb:.1f}"/>')
    ts = list(wide.index)
    for i in (0, n // 2, n - 1):
        parts.append(f'<text class="axis" x="{x(i):.1f}" y="{H - 10}" text-anchor="middle">{pd.Timestamp(ts[i]).strftime("%b %d %H:%M")}</text>')
    # series
    for slot, c in enumerate(cols, start=1):
        pts = " ".join(f"{x(i):.1f},{y(float(v)):.1f}" for i, v in enumerate(wide[c]))
        parts.append(f'<polyline class="s{slot}" points="{pts}"/>')
        label, _, _ = SERIES[c]
        vy = y(float(wide[c].iloc[-1]))
        parts.append(f'<circle class="d{slot}" cx="{x(n - 1):.1f}" cy="{vy:.1f}" r="4"/>')
        parts.append(f'<text class="lbl" x="{x(n - 1) + 10:.1f}" y="{vy + 4:.1f}">{_e(label)} <tspan class="lblv">${float(wide[c].iloc[-1]):,.0f}</tspan></text>')
    series_js = json.dumps([{"k": c, "label": SERIES[c][0], "slot": i + 1,
                             "v": [round(float(v), 2) for v in wide[c]]} for i, c in enumerate(cols)])
    times_js = json.dumps([pd.Timestamp(t).strftime("%b %d %H:%M") for t in ts])
    geom_js = json.dumps(dict(W=W, H=H, PAD_L=PAD_L, PAD_R=PAD_R, PAD_T=PAD_T, PAD_B=PAD_B, lo=lo, hi=hi, n=n))
    return f"""
<figure class="chart">
  <svg viewBox="0 0 {W} {H}" role="img" aria-label="Paper-trading equity of each strategy since 16 September 2026" id="eq">
    {''.join(parts)}
    <line id="cross" class="cross" y1="{PAD_T}" y2="{H - PAD_B}" style="display:none"/>
    <rect id="hit" x="{PAD_L}" y="{PAD_T}" width="{W - PAD_L - PAD_R}" height="{H - PAD_T - PAD_B}" fill="transparent"/>
  </svg>
  <div id="tip" class="tip" hidden></div>
  <figcaption>Hypothetical $10,000 per strategy, costs and slippage charged. Hover for any point.</figcaption>
</figure>
<script>
(function () {{
  var S = {series_js}, T = {times_js}, G = {geom_js};
  var svg = document.getElementById('eq'), hit = document.getElementById('hit'),
      cross = document.getElementById('cross'), tip = document.getElementById('tip');
  if (!svg || !hit) return;
  function xOf(i) {{ return G.PAD_L + (G.W - G.PAD_L - G.PAD_R) * (i / Math.max(G.n - 1, 1)); }}
  function show(ev) {{
    var r = svg.getBoundingClientRect();
    var px = (ev.clientX - r.left) / r.width * G.W;
    var i = Math.round((px - G.PAD_L) / (G.W - G.PAD_L - G.PAD_R) * (G.n - 1));
    i = Math.max(0, Math.min(G.n - 1, i));
    cross.setAttribute('x1', xOf(i)); cross.setAttribute('x2', xOf(i)); cross.style.display = '';
    var rows = S.map(function (s) {{
      return '<div class="tr"><span class="sw sw' + s.slot + '"></span>' + s.label +
             '<b>$' + s.v[i].toLocaleString(undefined, {{maximumFractionDigits: 0}}) + '</b></div>';
    }}).join('');
    tip.innerHTML = '<div class="tt">' + T[i] + ' UTC</div>' + rows;
    tip.hidden = false;
    var left = (xOf(i) / G.W) * r.width;
    tip.style.left = Math.min(Math.max(left, 8), r.width - tip.offsetWidth - 8) + 'px';
  }}
  hit.addEventListener('mousemove', show);
  hit.addEventListener('touchmove', function (e) {{ if (e.touches[0]) show(e.touches[0]); }}, {{passive: true}});
  svg.addEventListener('mouseleave', function () {{ tip.hidden = true; cross.style.display = 'none'; }});
}})();
</script>"""


# ---------------------------------------------------------------- page


def _tiles(last: dict, stats: dict, coll: dict) -> str:
    bench = last.get("hold_btc")
    sysm = last.get("memecoin_rules")
    rel = (sysm - bench) if (bench and sysm) else None
    t = []
    for k in ORDER:
        if k not in last:
            continue
        label, _, _ = SERIES[k]
        v = last[k]
        pct = (v / 10_000 - 1) * 100
        cls = "good" if pct > 0 else ("bad" if pct < 0 else "flat")
        t.append(f'<div class="tile"><div class="tl">{_e(label)}</div><div class="tv">${v:,.0f}</div>'
                 f'<div class="td {cls}">{pct:+.2f}%</div></div>')
    extra = ""
    if rel is not None:
        extra = (f'<p class="note">The research memecoin book is <b>${abs(rel):,.0f} {"ahead of" if rel > 0 else "behind"}</b> '
                 f'simply holding Bitcoin over the same window. That comparison, not the raw return, is the test.</p>')
    return f'<div class="tiles">{"".join(t)}</div>{extra}'


def build(standalone: bool = True, out: Path | None = None) -> Path:
    cfg = settings()
    now = datetime.now(timezone.utc)
    wide, last = _equity()
    stats, coll = _trade_stats(), _collection()
    mix, watch, holders, health = _safety_mix(), _watchlist(), _holders(), _health()
    spread = _holder_spread()
    mv = _majors_verdict()

    mix_html = " · ".join(f'<b>{int(r["n"])}</b> {_e(r["verdict"])}' for _, r in mix.iterrows()) or "no checks yet"

    rows = ""
    if stats.get("n"):
        for reason, r in stats["by_reason"].iterrows():
            cls = "good" if r["sum"] > 0 else "bad"
            sign = "+" if r["sum"] > 0 else "\u2212"
            rows += (f'<tr><td>{_e(str(reason).replace("_", " "))}</td><td class="num">{int(r["count"])}</td>'
                     f'<td class="num {cls}">{sign}${abs(r["sum"]):,.0f}</td></tr>')
    trades_tbl = (f'<div class="scroll"><table class="t"><thead><tr><th>How the trade ended</th><th class="num">Trades</th>'
                  f'<th class="num">Net P&amp;L</th></tr></thead><tbody>{rows}</tbody></table></div>') if rows else \
        '<p class="muted">No closed trades yet.</p>'

    wrows = ""
    for _, r in watch.iterrows():
        cand = isinstance(r["reasons"], str) and r["reasons"].startswith("RULES-BASELINE")
        badge = f'<span class="pill {"cand" if cand else r["action"].lower()}">{"CANDIDATE" if cand else _e(r["action"])}</span>'
        wrows += (f'<tr><td><b>{_e(r["symbol"] or "?")}</b><div class="sub">{_e(r["chain"])}</div></td><td>{badge}</td>'
                  f'<td class="why">{_e(r["reasons"])}<div class="zero">{_e(r["zero_risk_line"])}</div></td></tr>')
    watch_tbl = (f'<div class="scroll"><table class="t"><thead><tr><th>Token</th><th>Call</th><th>Why, and why it could go to zero</th></tr></thead>'
                 f'<tbody>{wrows}</tbody></table></div>') if wrows else '<p class="muted">Nothing on the watchlist right now.</p>'

    hrows = "".join(
        f'<tr><td><b>{_e(r["symbol"])}</b></td><td class="num">{r["top1_wallet_pct"]:.1f}%</td>'
        f'<td class="num">{r["top10_wallet_pct"]:.1f}%</td><td class="num">{r["pool_pct"]:.1f}%</td>'
        f'<td class="num">{int(r["n_wallets_gt_1pct"])}</td></tr>'
        for _, r in holders.iterrows() if pd.notna(r["top10_wallet_pct"]))
    holders_tbl = (f'<div class="scroll"><table class="t"><thead><tr><th>Token</th><th class="num">Largest wallet</th>'
                   f'<th class="num">Top 10 wallets</th><th class="num">In the pool</th><th class="num">Wallets &gt;1%</th>'
                   f'</tr></thead><tbody>{hrows}</tbody></table></div>') if hrows else \
        '<p class="muted">No holder snapshots in the last three hours.</p>'
    if spread.get("n"):
        holders_tbl = (f'<p>Across <b>{int(spread["n"])}</b> tokens measured in the last three hours, the typical token has '
                       f'<b>{float(spread["med"]):.0f}%</b> of its supply held by ten wallets. '
                       f'<b>{int(spread["under40"])} of {int(spread["n"])}</b> sit under the 40% line the rules baseline '
                       f'requires. Heavy concentration is normal for a new launch, and it is the single fastest way for a '
                       f'token to go to zero.</p>') + holders_tbl

    hh = "".join(f'<tr><td>{_e(r["source"])}</td><td class="num">{int(r["pct"])}%</td><td class="num">{int(r["n"])}</td></tr>'
                 for _, r in health.iterrows())
    health_tbl = (f'<div class="scroll"><table class="t"><thead><tr><th>Data source</th><th class="num">Calls that worked</th>'
                  f'<th class="num">Calls</th></tr></thead><tbody>{hh}</tbody></table></div>') if hh else \
        '<p class="muted">No calls recorded in the last three hours.</p>'

    eq_rows = ""
    if not wide.empty:
        step = max(len(wide) // 12, 1)
        for ts, row in list(wide.iloc[::step].iterrows()) + [(wide.index[-1], wide.iloc[-1])]:
            cells = "".join(f'<td class="num">${float(row[c]):,.0f}</td>' for c in ORDER if c in wide.columns)
            eq_rows += f'<tr><td>{pd.Timestamp(ts).strftime("%b %d %H:%M")}</td>{cells}</tr>'
    eq_head = "".join(f'<th class="num">{_e(SERIES[c][0])}</th>' for c in ORDER if c in wide.columns)

    auc_line = ""
    if mv:
        auc_line = (f'Best walk-forward area under the curve was <b>{mv["best_auc"]:.2f}</b> '
                    f'({_e(mv["best_model"])}). A coin flip is 0.50.')

    since = pd.Timestamp(coll["since"]).strftime("%d %b") if coll.get("since") is not None and pd.notna(coll.get("since")) else "—"
    P = cfg["paper_trading"]
    return _write(standalone, out, dict(
        now=now, tiles=_tiles(last, stats, coll), chart=_sparkline(wide), trades_tbl=trades_tbl, stats=stats,
        watch_tbl=watch_tbl, holders_tbl=holders_tbl, health_tbl=health_tbl, mix_html=mix_html, coll=coll,
        since=since, auc_line=auc_line, eq_rows=eq_rows, eq_head=eq_head, P=P))


CSS = """
:root{color-scheme:light;--bg:#fcfcfb;--surface:#fff;--line:#e6e5e0;--ink:#0b0b0b;--ink2:#52514e;--muted:#77756e;
--s1:#2a78d6;--s2:#eb6834;--s3:#1baf7a;--s4:#eda100;--good:#0a7d4f;--bad:#c0392b;--warn:#b07000;--accent:#2a78d6}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){color-scheme:dark;--bg:#141413;--surface:#1a1a19;
--line:#33322f;--ink:#fff;--ink2:#c3c2b7;--muted:#96948b;--s1:#3987e5;--s2:#d95926;--s3:#199e70;--s4:#c98500;
--good:#3dbd85;--bad:#e66767;--warn:#d6a340;--accent:#3987e5}}
:root[data-theme="dark"]{color-scheme:dark;--bg:#141413;--surface:#1a1a19;--line:#33322f;--ink:#fff;--ink2:#c3c2b7;
--muted:#96948b;--s1:#3987e5;--s2:#d95926;--s3:#199e70;--s4:#c98500;--good:#3dbd85;--bad:#e66767;--warn:#d6a340;--accent:#3987e5}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.6 ui-sans-serif,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;
-webkit-text-size-adjust:100%}
.wrap{max-width:980px;margin:0 auto;padding:32px 16px 64px}
h1{font-size:1.6rem;letter-spacing:-.02em;margin:0 0 4px}
h2{font-size:1.1rem;letter-spacing:-.01em;margin:38px 0 10px;padding-top:16px;border-top:1px solid var(--line)}
p{margin:.5em 0}
.muted,.sub,figcaption{color:var(--muted);font-size:.86rem}
.stamp{color:var(--ink2);font-size:.9rem;margin-bottom:18px}
.banner{border-left:3px solid var(--accent);background:var(--surface);padding:12px 16px;border-radius:0 8px 8px 0;margin:18px 0}
.banner b{color:var(--ink)}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:10px;margin:14px 0}
.tile{background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:12px 14px}
.tl{color:var(--muted);font-size:.8rem}
.tv{font-size:1.32rem;font-weight:650;letter-spacing:-.02em;margin-top:2px}
.td{font-size:.85rem;font-weight:600}
.good{color:var(--good)}.bad{color:var(--bad)}.flat{color:var(--muted)}
.note{background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:12px 14px;font-size:.92rem}
.chart{margin:16px 0 8px;position:relative}
svg{width:100%;height:auto;display:block;overflow:visible}
.grid{stroke:var(--line);stroke-width:1}
.baseline{stroke:var(--muted);stroke-width:1;stroke-dasharray:3 4;opacity:.7}
.cross{stroke:var(--muted);stroke-width:1;opacity:.6}
.axis{fill:var(--muted);font-size:11px}
.lbl{fill:var(--ink2);font-size:11.5px;font-weight:600}
.lblv{fill:var(--ink);font-weight:700}
polyline{fill:none;stroke-width:2;stroke-linejoin:round;stroke-linecap:round}
.s1{stroke:var(--s1)}.s2{stroke:var(--s2)}.s3{stroke:var(--s3)}.s4{stroke:var(--s4)}
.d1{fill:var(--s1)}.d2{fill:var(--s2)}.d3{fill:var(--s3)}.d4{fill:var(--s4)}
.tip{position:absolute;top:0;background:var(--surface);border:1px solid var(--line);border-radius:8px;padding:8px 10px;
font-size:.82rem;pointer-events:none;box-shadow:0 4px 16px rgba(0,0,0,.14);min-width:190px}
.tt{color:var(--muted);margin-bottom:4px}
.tr{display:flex;align-items:center;gap:6px;white-space:nowrap}
.tr b{margin-left:auto}
.sw{width:9px;height:9px;border-radius:2px;display:inline-block}
.sw1{background:var(--s1)}.sw2{background:var(--s2)}.sw3{background:var(--s3)}.sw4{background:var(--s4)}
.scroll{overflow-x:auto;-webkit-overflow-scrolling:touch}
table.t{width:100%;border-collapse:collapse;font-size:.9rem;margin:8px 0;min-width:520px}
table.t th{text-align:left;color:var(--muted);font-weight:600;font-size:.8rem;padding:6px 8px;border-bottom:1px solid var(--line)}
table.t td{padding:7px 8px;border-bottom:1px solid var(--line);vertical-align:top}
td.num,th.num{text-align:right;font-variant-numeric:tabular-nums}
.why{font-size:.85rem;color:var(--ink2)}
.zero{color:var(--warn);font-size:.82rem;margin-top:3px}
.pill{display:inline-block;padding:2px 8px;border-radius:999px;font-size:.72rem;font-weight:700;letter-spacing:.02em;white-space:nowrap}
.pill.cand{background:var(--s1);color:#fff}
.pill.watch{background:var(--surface);border:1px solid var(--line);color:var(--ink2)}
.pill.avoid{background:var(--bad);color:#fff}
details{margin:10px 0}summary{cursor:pointer;color:var(--accent);font-size:.9rem}
.foot{margin-top:40px;padding-top:16px;border-top:1px solid var(--line);color:var(--muted);font-size:.85rem}
@media (max-width:640px){.wrap{padding:20px 16px 48px}h1{font-size:1.35rem}.lbl{font-size:10px}
.tv{font-size:1.15rem}}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
"""


ARTIFACT_FONTS = """
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:wght@400;600;700&display=swap">
<style>
body{font-family:"IBM Plex Sans",ui-sans-serif,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
h1,h2{font-family:"IBM Plex Sans",ui-sans-serif,system-ui,sans-serif;font-weight:700}
.tv,.td,td.num,th.num,.axis,.lbl,.lblv,.stamp{font-family:"IBM Plex Mono",ui-monospace,SFMono-Regular,Menlo,monospace}
.tl,table.t th{font-family:"IBM Plex Mono",ui-monospace,monospace;text-transform:uppercase;letter-spacing:.06em;font-size:.7rem}
.tv{letter-spacing:-.01em}
</style>
"""


def _write(standalone: bool, out: Path | None, d: dict) -> Path:
    s, coll, P = d["stats"], d["coll"], d["P"]
    n = s.get("n", 0)
    pf = f'{s["profit_factor"]:.2f}' if s.get("profit_factor") else "—"
    stat_line = (f'{n} closed trades · {s.get("win_rate", 0):.0f}% ended in profit · profit factor {pf} · '
                 f'worst single trade \u2212${abs(s.get("worst", 0)):,.0f}') if n else "No closed trades yet."
    weeks_note = (f'The go/no-go report needs at least {P["min_weeks"]} weeks and {P["min_memecoin_trades"]} memecoin '
                  f'trades. So far: {n}.')
    head = (f"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Predix</title>
<meta name="description" content="Advisory crypto market intelligence: paper-trading track record, memecoin safety screening and data health.">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Ctext y='.9em' font-size='90'%3E%F0%9F%93%A1%3C/text%3E%3C/svg%3E">
<style>{CSS}</style></head><body>"""
            if standalone else f"<title>Predix</title>\n<style>{CSS}</style>{ARTIFACT_FONTS}")
    tail = "</div></body></html>" if standalone else "</div>"
    html_doc = f"""{head}<div class="wrap">

<h1>Predix</h1>
<div class="stamp">Advisory crypto market intelligence · generated {d["now"].strftime("%d %B %Y, %H:%M")} UTC</div>

<div class="banner">
<b>This is not advice and nothing here is a trade.</b> The system holds no keys, connects to no wallet and places no
orders. Every number below comes from a paper book that exists only to build an honest track record. Read the
comparison against simply holding Bitcoin before you read anything else.
</div>

<h2>Paper trading against the baselines</h2>
{d["tiles"]}
{d["chart"]}
<p class="muted">{stat_line}</p>
<details><summary>Show the equity numbers as a table</summary>
<div class="scroll"><table class="t"><thead><tr><th>Time (UTC)</th>{d["eq_head"]}</tr></thead><tbody>{d["eq_rows"]}</tbody></table></div>
</details>
{d["trades_tbl"]}
<p class="muted">{weeks_note}</p>

<h2>Where the two modules stand</h2>
<p><b>Major coins: not shipping buy signals.</b> Walk-forward testing found no edge over a seven-day horizon, so the
module publishes market context and WATCH only. {d["auc_line"]}</p>
<p><b>Memecoins: research only.</b> The safety gate runs first and a hard failure forces AVOID no matter what the
price is doing. What the paper book trades is a rules baseline, kept so a future model has something honest to beat.
No memecoin is ever presented as a buy.</p>

<h2>Memecoin watchlist right now</h2>
{d["watch_tbl"]}

<h2>Who actually holds these tokens</h2>
<p class="muted">Recorded from the Solana chain every 15 minutes. Pool vaults are separated from real wallets, so
"top 10 wallets" is not inflated by the liquidity pool itself.</p>
{d["holders_tbl"]}

<h2>Safety screening</h2>
<p>Verdicts in the last 24 hours: {d["mix_html"]}.</p>
<p class="muted">A failing token is marked AVOID regardless of momentum or hype. That rule is in code, not policy.</p>

<h2>Collection</h2>
<div class="tiles">
<div class="tile"><div class="tl">Tokens tracked</div><div class="tv">{int(coll.get("tokens") or 0):,}</div><div class="td flat">since {d["since"]}</div></div>
<div class="tile"><div class="tl">Price snapshots</div><div class="tv">{int(coll.get("snaps") or 0):,}</div><div class="td flat">every 5 minutes</div></div>
<div class="tile"><div class="tl">Safety checks</div><div class="tv">{int(coll.get("checks") or 0):,}</div><div class="td flat">run so far</div></div>
<div class="tile"><div class="tl">Holder snapshots</div><div class="tv">{int(coll.get("holders") or 0):,}</div><div class="td flat">Solana</div></div>
</div>
<p class="muted">Dead and rugged tokens are never removed. Training on survivors only would flatter every result.</p>

<h2>Data sources, last three hours</h2>
{d["health_tbl"]}

<div class="foot">
Generated by <code>predix report</code>. The full interactive dashboard (run a safety check on any address, screen the
trending feed, reliability plots) is the Streamlit app — this page is the always-on summary that needs no server.
</div>
{tail}"""
    dest = out or OUT
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(html_doc, encoding="utf-8")
    return dest


def main() -> Path:
    p = build()
    print(f"wrote {p} ({p.stat().st_size / 1024:.0f} KB)")
    return p
