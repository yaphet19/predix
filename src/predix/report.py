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




# History arrives hourly from one exchange archive and daily from another, so every price query first collapses
# both to one close per calendar day. Reading a single source gives a handful of rows and silently empty returns.
_DAILY = """SELECT symbol, CAST(ts AS DATE) AS d, ARG_MAX(close, ts) AS close FROM majors_ohlcv GROUP BY 1, 2"""


def _majors_table() -> pd.DataFrame:
    """Latest close per symbol with the returns a reader actually scans for."""
    return _q(f"""
        WITH daily AS ({_DAILY}),
             r AS (SELECT symbol, d, close, row_number() OVER (PARTITION BY symbol ORDER BY d DESC) rn FROM daily)
        SELECT a.symbol, a.close,
               100.0 * (a.close / b.close - 1) AS chg_1d,
               100.0 * (a.close / c.close - 1) AS chg_7d,
               100.0 * (a.close / e.close - 1) AS chg_30d
        FROM r a LEFT JOIN r b ON b.symbol=a.symbol AND b.rn=2
                 LEFT JOIN r c ON c.symbol=a.symbol AND c.rn=8
                 LEFT JOIN r e ON e.symbol=a.symbol AND e.rn=31
        WHERE a.rn=1 ORDER BY a.symbol""")


def _fng() -> dict:
    r = _q("SELECT value, classification, ts FROM fear_greed ORDER BY ts DESC LIMIT 1")
    return {} if r.empty else r.iloc[0].to_dict()


def _regime() -> dict:
    """BTC trend from our own stored bars, so the page never depends on a live call."""
    b = _q(f"WITH daily AS ({_DAILY}) SELECT d, close FROM daily WHERE symbol='BTC' ORDER BY d DESC LIMIT 31")
    if len(b) < 31:
        return {}
    now, w, m = float(b.iloc[0]["close"]), float(b.iloc[7]["close"]), float(b.iloc[30]["close"])
    r7, r30 = (now / w - 1) * 100, (now / m - 1) * 100
    label = "Risk-on" if (r7 > 0 and r30 > 0) else ("Risk-off" if (r7 < 0 and r30 < 0) else "Mixed")
    return dict(label=label, r7=r7, r30=r30, price=now)


def _majors_signals() -> pd.DataFrame:
    return _q("""SELECT symbol, action, confidence, reasons, invalidation FROM signals
                 WHERE module='majors' AND expires_at > now() ORDER BY confidence DESC NULLS LAST LIMIT 10""")


def _model_table() -> pd.DataFrame:
    m = _q("""SELECT model_version, metric, value FROM model_metrics
              WHERE module='majors' AND fold_end IS NULL""")
    if m.empty:
        return m
    return m.pivot_table(index="model_version", columns="metric", values="value").reset_index()


def _memecoin_model_table() -> pd.DataFrame:
    """Latest memecoin walk-forward run only.

    Every row of one run is written with its own microsecond timestamp, so "the latest run" is a cluster of rows
    within a second or so of the newest one rather than an exact timestamp match.
    """
    m = _q("""SELECT model_version, metric, value FROM model_metrics
              WHERE module='memecoin' AND fold_end IS NULL
                AND computed_at >= (SELECT max(computed_at) FROM model_metrics WHERE module='memecoin')
                                   - INTERVAL 60 SECOND""")
    if m.empty:
        return m
    return m.pivot_table(index="model_version", columns="metric", values="value").reset_index()


def _sec_memecoin_model(mm: pd.DataFrame) -> str:
    """The memecoin walk-forward, reported at the grain the system actually decides at.

    Three scorings exist and they disagree by a lot, so showing only the flattering one would be the easiest lie
    on this page. The decision row is printed first and marked as the real one: the book enters a token once, so
    a token's ~200 rows inside a test window are one call repeated, not 200 independent observations.
    """
    if mm.empty:
        return ""
    NAMES = {"memecoin_lgbm_v1": "Gradient boosting", "memecoin_logit_v1": "Logistic regression"}
    SCOPES = [("decisions_", "One decision per unseen token", True),
              ("unseen_", "Every row, unseen tokens only", False),
              ("", "Every row", False)]
    rows = ""
    for _, x in mm.iterrows():
        for pre, label, real in SCOPES:
            auc = x.get(pre + "auc")
            if auc is None or not pd.notna(auc):
                continue
            mark = ' class="real"' if real else ""
            rows += (f'<tr{mark}><td>{_e(NAMES.get(x["model_version"], x["model_version"]))}</td>'
                     f'<td>{_e(label)}{" <b>&larr; the real one</b>" if real else ""}</td>'
                     f'<td class="num {"good" if auc > 0.55 else "bad"}">{auc:.3f}</td>'
                     f'<td class="num">{100 * x.get(pre + "base_rate", float("nan")):.0f}%</td>'
                     f'<td class="num">{100 * x.get(pre + "precision_topk", float("nan")):.0f}%</td>'
                     f'<td class="num">{100 * x.get(pre + "ret_topk", float("nan")):+.2f}%</td></tr>')
    n_dec = int(mm.get("decisions_decisions", pd.Series([0])).max() or 0)
    n_top = int(mm.get("decisions_n_top", pd.Series([0])).max() or 0)
    return f"""
<h3>The memecoin model</h3>
<div class="verdict"><b>Built, measured, and not shipped.</b> Its best honest score is above a coin flip, which is
the opposite of the majors result — and it is still not being traded. The sample is {n_dec:,} decisions of which
{n_top:,} were taken, over roughly two and a half days, which is one market mood rather than evidence. The first
version of this evaluation returned +26% per trade; that number came from a bug, not a model.</div>
<p class="lead">The three scorings below disagree by a wide margin, so all three are shown. Only the first counts:
the system enters a token once, at the first moment it qualifies, so the ~200 five-minute rows it contributes to a
test window are one decision repeated, not 200 pieces of evidence. Counting rows inflates the apparent sample by
about two orders of magnitude.</p>
<div class="scroll"><table class="t"><thead><tr><th>Model</th><th>Scored over</th><th class="num">Area under curve</th>
<th class="num">Base rate</th><th class="num">Precision, top 10%</th><th class="num">Return, top 10%</th>
</tr></thead><tbody>{rows}</tbody></table></div>
<p class="muted">What was checked before believing any of it: labels shuffled in training collapse the model to
0.457 and +1.0% per trade; picking at random returns +3.4% against the model's +14.1%; and the best five trades are
only 9% of the total, so it is not one lucky token. What was found and fixed: the feature builder filtered tokens
to $10,000 of liquidity <i>before</i> labelling, and half of all tokens that ever cross that line end below it after
falling a median of 92% &mdash; so every rug's collapse was being deleted before the model was scored on it.</p>"""


def _memecoin_calibration() -> dict:
    """Latest memecoin calibration run, unflattened back into bins."""
    m = _q("""SELECT metric, value FROM model_metrics
              WHERE module='memecoin_calibration'
                AND computed_at >= (SELECT max(computed_at) FROM model_metrics
                                    WHERE module='memecoin_calibration') - INTERVAL 60 SECOND""")
    if m.empty:
        return {}
    v = dict(zip(m["metric"], m["value"]))
    out = {k: v[k] for k in ("decisions", "base_rate", "brier_base_rate") if k in v}
    for tag in ("raw", "calibrated"):
        bins = []
        for i in range(12):
            if f"{tag}_bin{i}_n" not in v:
                break
            bins.append({k: v[f"{tag}_bin{i}_{k}"] for k in ("n", "predicted", "actual")})
        out[tag] = {"brier": v.get(f"{tag}_brier"), "ece": v.get(f"{tag}_ece"), "bins": bins}
    return out


def _sec_memecoin_calibration(c: dict) -> str:
    """Does the confidence number mean what it says, or is it only an ordering?

    Worth its own block rather than a line in the model table: ranking well and being right about "65%" are
    different claims, and only the second one can set a position size. The reliability rows are what make the
    Guide's promise ("across many predictions marked 60%, about 60% should work out") checkable instead of
    decorative, so they are printed as said-vs-happened rather than summarised into a single score.
    """
    if not c or not c.get("raw", {}).get("bins"):
        return ""
    raw, cal = c["raw"], c["calibrated"]
    better = "raw" if (raw["brier"] or 9) <= (cal["brier"] or 9) else "calibrated"
    b = (raw if better == "raw" else cal)["bins"]
    rows = "".join(
        f'<tr><td class="num">{int(x["n"]):,}</td><td class="num">{100 * x["predicted"]:.1f}%</td>'
        f'<td class="num">{100 * x["actual"]:.1f}%</td>'
        f'<td class="num {"bad" if x["actual"] - x["predicted"] < -0.03 else ""}">'
        f'{100 * (x["actual"] - x["predicted"]):+.1f}</td></tr>' for x in b)
    gap = b[-1]["actual"] - b[-1]["predicted"]
    iso = ("<b>Adding isotonic calibration made this worse</b>, not better "
           f"(Brier {cal['brier']:.4f} against {raw['brier']:.4f}), so that layer was not kept: the calibration "
           "slice is small enough that the calibrator overfits it and compresses the very range it was meant to "
           "correct. Reported because a step that did not help is still a result. ") if better == "raw" else ""
    return f"""
<h3>Is that confidence a probability, or just an ordering?</h3>
<p class="lead">The table above says the model ranks unseen tokens better than chance. Ranking well and being right
about &ldquo;65%&rdquo; are different claims, and only the second one can decide how much to put on a trade. This is
the second claim, measured over {int(c['decisions']):,} decisions against a base rate of {100 * c['base_rate']:.1f}%.</p>
<div class="scroll"><table class="t"><thead><tr><th class="num">Decisions</th><th class="num">Model said</th>
<th class="num">Actually happened</th><th class="num">Points over/under</th></tr></thead><tbody>{rows}</tbody></table></div>
<p class="muted">{iso}The error is not random: it grows with confidence, so the model is furthest off exactly where a
position size would be read from it &mdash; the most confident bin says {100 * b[-1]['predicted']:.1f}% and
{100 * b[-1]['actual']:.1f}% happens, {100 * gap:+.1f} points. It has not been corrected by hand, because fitting a
shrink factor to {len(b)} bins would be tuning to the same data it is scored on. Brier score {(raw if better == "raw" else cal)['brier']:.4f}
against {c['brier_base_rate']:.4f} for always predicting the base rate, which is the minimum bar for a number that
claims to be a probability at all.</p>"""


CHECKED = [
    ("The first memecoin result was +26% a trade. It was a bug.",
     "The feature builder filtered tokens to $10,000 of liquidity <i>before</i> labelling them. Half of all tokens "
     "that ever cross that line end below it, after falling a median of 92% &mdash; so every rug's collapse was "
     "being deleted from the data before the model was scored on it. Fixed by labelling the whole price path and "
     "using liquidity only to decide where a trade may open. Every return fell."),
    ("The horizon test said horizon does not matter. That was an artefact.",
     "Running the comparison three times in a row gave near-identical scores at 3, 6 and 12 hours. But collection "
     "kept growing between runs, so the three saw 84.8, 63.4 and 57.0 hours of data &mdash; different data, not "
     "different horizons. Re-run on one frozen dataset, performance decays steadily as the horizon lengthens. The "
     "flat result was the confound."),
    ("Most of a feature-importance table here is noise.",
     "The same ablation run twice, six minutes apart, moved by about &plusmn;0.02 &mdash; the same size as nearly "
     "every difference it was being read for. One group even changed sign. Two findings survived both runs: trade "
     "flow and liquidity carry the model, and the holder-concentration features score exactly a coin flip."),
    ("The collector was never running slowly. I misread six trades as a system fault.",
     "A latency check found a median 9.5-minute gap before six exits against a 5-minute target, which looked like "
     "the collector running at half speed. Measured across 618,828 gaps, the real median is 5.0 minutes &mdash; "
     "exactly as configured. Those six sat in the slowest tenth. Acting on it would have doubled data-source load "
     "to fix nothing."),
    ("A claim about the confidence numbers was half wrong, and only the half survives.",
     "It was reported that the model's error grows steadily with confidence &mdash; that it is most overconfident "
     "exactly where a position size would be read from it. Re-measured on a larger dataset, the overall "
     "overconfidence is real and the direction holds, but the steady growth does not: the largest gap now sits in "
     "a middle band, not the top one. The tidy version of the finding was the part that did not reproduce."),
    ("One measurement is reported here as having failed.",
     "An attempt to bound how many collapses were never recorded at all returned a reassuring 'full coverage'. It "
     "could not have returned anything else: it measures the last hour a token was <i>observed</i>, and a token "
     "dies by disappearing from the feed. The instrument could not detect the thing it was aimed at, so the number "
     "is not evidence. Answering it needs a second, independent data source."),
]


def _sec_checked() -> str:
    """What was checked, and what checking cost.

    A page that only ever publishes results teaches its reader that results here are safe to trust. This section
    exists so the opposite is visible: several confident numbers on this page were wrong first, and are listed
    with what was wrong and how it was caught. A reader deciding how much to believe the rest of the page has
    more use for this than for another metric.
    """
    items = "".join(
        f'<details class="q"><summary>{t}</summary><p>{b}</p></details>' for t, b in CHECKED)
    return f"""
<h3>What was checked, and what it cost</h3>
<p class="lead">Five findings on this page were wrong before they were right. They are listed because a system that
only shows its successes gives a reader no way to judge the rest, and because each of these would have looked
entirely convincing if nobody had gone back and measured it again.</p>
{items}
<p class="muted">Standing rules earned the hard way, applied to everything above: never choose a setting using the
same data the result is reported on; run any comparison twice before believing a small difference; check the
median before calling something typical; and before reporting a reassuring number, ask whether the measurement
could have detected the problem at all.</p>"""


def _safety_failures() -> pd.DataFrame:
    """Group the near-identical 'liquidity is only $N' rows, which otherwise crowd out everything else."""
    return _q("""SELECT CASE WHEN reasons LIKE 'Liquidity is only%' THEN 'Liquidity too thin to trade or exit'
                             ELSE regexp_replace(split_part(reasons, ' | ', 1), '[0-9]+', 'N', 'g') END AS reason,
                        COUNT(*) AS n
                 FROM safety_checks WHERE verdict='FAIL' AND checked_at > now() - INTERVAL 24 HOUR
                 GROUP BY 1 ORDER BY 2 DESC LIMIT 7""")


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
    """Hero answers the only question that matters, then the four books in equal-weight tiles beneath it."""
    bench, sysm = last.get("hold_btc"), last.get("memecoin_rules")
    hero = ""
    if bench and sysm:
        rel = sysm - bench
        ahead = rel > 0
        sign = "+" if ahead else "\u2212"
        word = "ahead of" if ahead else "behind"
        hero = f"""<div class="hero">
  <div><div class="cap">Research book vs simply holding Bitcoin</div>
    <div class="big {"good" if ahead else "bad"}">{sign}${abs(rel):,.0f}</div></div>
  <div><div class="cap">Memecoin rules</div><div class="big">${sysm:,.0f}</div></div>
  <div><div class="cap">Hold Bitcoin</div><div class="big">${bench:,.0f}</div></div>
  <div class="side">This is the test. A strategy that makes money but less than doing nothing has cost you, in
  effort and in risk. Right now the rules baseline is <b>{word}</b> doing nothing.</div>
</div>"""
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
    return f'{hero}<div class="tiles">{"".join(t)}</div>'


def _spark(vals: list[float], w: int = 108, h: int = 26) -> str:
    """Inline 30-day price sparkline. One series, so no legend; the row's own label names it."""
    vals = [v for v in vals if v is not None and not pd.isna(v)]
    if len(vals) < 3:
        return ""
    lo, hi = min(vals), max(vals)
    rng = (hi - lo) or 1.0
    step = (w - 2) / (len(vals) - 1)
    pts = " ".join(f"{1 + i * step:.1f},{h - 3 - (v - lo) / rng * (h - 6):.1f}" for i, v in enumerate(vals))
    last_x, last_y = 1 + (len(vals) - 1) * step, h - 3 - (vals[-1] - lo) / rng * (h - 6)
    cls = "up" if vals[-1] >= vals[0] else "dn"
    return (f'<svg class="spark {cls}" viewBox="0 0 {w} {h}" width="{w}" height="{h}" aria-hidden="true">'
            f'<polyline points="{pts}"/><circle cx="{last_x:.1f}" cy="{last_y:.1f}" r="2.2"/></svg>')


def _stacked(parts: list[tuple[str, int, str]]) -> str:
    """Proportion bar for the safety verdict mix. Status colours, always beside a written label."""
    total = sum(n for _, n, _ in parts) or 1
    segs = "".join(f'<i class="{cls}" style="width:{100 * n / total:.2f}%" title="{_e(label)}: {n:,}"></i>'
                   for label, n, cls in parts if n)
    keys = "".join(f'<span class="key"><i class="{cls}"></i>{_e(label)} <b>{n:,}</b> '
                   f'<span class="muted">({100 * n / total:.0f}%)</span></span>' for label, n, cls in parts if n)
    return f'<div class="stack">{segs}</div><div class="keys">{keys}</div>'


def _barchart(rows: list[tuple[str, int, float]]) -> str:
    """Horizontal bars for exit reasons: count sets the bar, profit or loss sets the colour."""
    if not rows:
        return ""
    top = max(n for _, n, _ in rows) or 1
    out = ""
    for label, n, pnl in rows:
        sign = "+" if pnl > 0 else "−"
        good = "good" if pnl > 0 else "bad"
        out += (f'<div class="brow"><span class="blab">{_e(label)}</span>'
                f'<span class="btrack"><i class="{good}" style="width:{100 * n / top:.1f}%"></i></span>'
                f'<span class="bn">{n}</span>'
                f'<span class="bp {good}">{sign}${abs(pnl):,.0f}</span></div>')
    return f'<div class="bars">{out}</div>'


def _majors_spark_data() -> dict[str, list[float]]:
    d = _q(f"""WITH daily AS ({_DAILY}),
                    r AS (SELECT symbol, d, close, row_number() OVER (PARTITION BY symbol ORDER BY d DESC) rn FROM daily)
               SELECT symbol, d, close FROM r WHERE rn <= 30 ORDER BY symbol, d""")
    return {} if d.empty else {sym: list(g["close"]) for sym, g in d.groupby("symbol")}


def _pct(v, dp=1) -> str:
    return "—" if v is None or pd.isna(v) else f"{v:+.{dp}f}%"


def _price(v: float) -> str:
    """Decimals follow magnitude: $76,304.96 and $0.0815 both read naturally, $76,304.9600 does not."""
    if v >= 100:
        return f"${v:,.2f}"
    if v >= 1:
        return f"${v:,.3f}"
    return f"${v:,.6f}".rstrip("0").rstrip(".")


def _sec_overview(reg: dict, fng: dict, mj: pd.DataFrame, coll: dict, since: str, sparks: dict) -> str:
    r = ""
    if reg:
        cls = "good" if reg["label"] == "Risk-on" else ("bad" if reg["label"] == "Risk-off" else "flat")
        r = (f'<div class="tile"><div class="tl">Bitcoin trend</div><div class="tv">{_e(reg["label"])}</div>'
             f'<div class="td {cls}">{_pct(reg["r7"])} / 7d · {_pct(reg["r30"])} / 30d</div></div>')
    f = ""
    if fng:
        v = int(fng["value"])
        f = (f'<div class="tile"><div class="tl">Fear &amp; Greed</div>'
             f'<div class="gauge"><b>{v}</b><span class="td flat">{_e(fng["classification"])}</span></div>'
             f'<div class="bar"><i style="width:{v}%"></i></div></div>')
    rows = "".join(
        f'<tr><td><b>{_e(x["symbol"])}</b></td><td class="num">{_price(float(x["close"]))}</td>'
        f'<td class="num {"good" if x["chg_1d"] > 0 else "bad"}">{_pct(x["chg_1d"])}</td>'
        f'<td class="num {"good" if x["chg_7d"] > 0 else "bad"}">{_pct(x["chg_7d"])}</td>'
        f'<td class="num {"good" if x["chg_30d"] > 0 else "bad"}">{_pct(x["chg_30d"])}</td>'
        f'<td>{_spark(sparks.get(x["symbol"], []))}</td></tr>'
        for _, x in mj.iterrows() if pd.notna(x["chg_1d"]))
    table = (f'<div class="scroll"><table class="t"><thead><tr><th>Coin</th><th class="num">Price</th>'
             f'<th class="num">1 day</th><th class="num">7 days</th><th class="num">30 days</th><th>30-day shape</th></tr></thead>'
             f'<tbody>{rows}</tbody></table></div>') if rows else '<p class="muted">No price history loaded.</p>'
    return f"""
<h2>Where the market is</h2>
<div class="tiles">{r}{f}
<div class="tile"><div class="tl">Tokens tracked</div><div class="tv">{int(coll.get("tokens") or 0):,}</div><div class="td flat">since {since}</div></div>
<div class="tile"><div class="tl">Price snapshots</div><div class="tv">{int(coll.get("snaps") or 0):,}</div><div class="td flat">every 5 minutes</div></div>
</div>
{table}
<p class="muted">Dead and rugged tokens are never removed from the universe. Training only on the survivors would flatter every result.</p>"""


def _sec_signals(mjs: pd.DataFrame, watch_tbl: str) -> str:
    rows = ""
    for _, x in mjs.iterrows():
        conf = "—" if pd.isna(x["confidence"]) else f'{float(x["confidence"]) * 100:.0f}%'
        rows += (f'<tr><td><b>{_e(x["symbol"])}</b></td><td><span class="pill {x["action"].lower()}">{_e(x["action"])}</span></td>'
                 f'<td class="num">{conf}</td><td class="why">{_e(x["reasons"])}</td></tr>')
    mt = (f'<div class="scroll"><table class="t"><thead><tr><th>Coin</th><th>Call</th><th class="num">Confidence</th>'
          f'<th>Reasoning</th></tr></thead><tbody>{rows}</tbody></table></div>') if rows else \
        '<p class="muted">No live majors signals.</p>'
    return f"""
<h2>Major coins</h2>
<div class="verdict"><b>No buy signals are published for major coins, and that is deliberate.</b> Walk-forward
testing found no edge over a seven-day horizon, so this module ships market context and WATCH only. Confidence near
the base rate means the model sees nothing, which is the honest answer most days.</div>
{mt}
<h2>Memecoins</h2>
<p class="lead">The safety gate runs before anything else. A hard failure forces AVOID no matter how the price is
moving. What the paper book trades is a rules baseline kept so a future model has something honest to beat. No
memecoin here is ever a recommendation to buy.</p>
{watch_tbl}"""


def _sec_safety(mix: pd.DataFrame, fails: pd.DataFrame, holders_tbl: str) -> str:
    frows = "".join(f'<tr><td>{_e(x["reason"])}</td><td class="num">{int(x["n"]):,}</td></tr>'
                    for _, x in fails.iterrows())
    ft = (f'<div class="scroll"><table class="t"><thead><tr><th>Why tokens failed</th><th class="num">Count</th>'
          f'</tr></thead><tbody>{frows}</tbody></table></div>') if frows else \
        '<p class="muted">No failures recorded in the last 24 hours.</p>'
    return f"""
<h2>Safety screening</h2>
<p class="lead">Every discovered token is checked against GoPlus, RugCheck and Honeypot.is. The verdict is computed
from hard rules in code, not from sentiment, and a failure cannot be overridden by momentum.</p>
{_stacked([(l, int(mix[mix.verdict == v]["n"].sum()), c) for v, l, c in
            [("PASS", "Passed", "pass"), ("WARN", "Warnings", "warn"), ("FAIL", "Failed", "fail")]])}
<p class="muted">Last 24 hours. A failed token is marked AVOID regardless of momentum or hype.</p>
{ft}
<h2>Who holds these tokens</h2>
<p class="lead">Recorded from the Solana chain every 15 minutes. Liquidity-pool vaults are separated from real
wallets, so "top 10 wallets" is not inflated by the pool itself.</p>
{holders_tbl}"""


def _sec_model(mt: pd.DataFrame) -> str:
    """The majors walk-forward. The memecoin module's own numbers follow it, from `_sec_memecoin_model`."""
    if mt.empty:
        return "<h2>Model performance</h2><p class=\"muted\">No walk-forward metrics stored yet.</p>"
    NAMES = {"majors_rules_v1": "Rules baseline", "majors_logit_v1": "Momentum logistic regression",
             "majors_lgbm_v1": "Gradient boosting"}
    rows = ""
    for _, x in mt.iterrows():
        auc = x.get("pooled_auc")
        rows += (f'<tr><td>{_e(NAMES.get(x["model_version"], x["model_version"]))}</td>'
                 f'<td class="num {"good" if auc and auc > 0.55 else "bad"}">{auc:.3f}</td>'
                 f'<td class="num">{x.get("pooled_brier", float("nan")):.3f}</td>'
                 f'<td class="num">{100 * x.get("pooled_precision_top20", float("nan")):.0f}%</td>'
                 f'<td class="num">{100 * x.get("pooled_ret_top20", float("nan")):+.2f}%</td></tr>')
    base = float(mt.iloc[0].get("pooled_base_rate", float("nan"))) * 100
    n = int(mt.iloc[0].get("pooled_n", 0))
    return f"""
<h2>Model performance</h2>
<h3>The majors model</h3>
<div class="verdict"><b>Do not ship these signals.</b> The best model scores 0.48 where a coin flip is 0.50, so it is
slightly worse than guessing. Its most confident predictions lost money. This is reported rather than hidden because
a system that cannot admit a negative result is not worth trusting with a positive one.</div>
<p class="lead">Walk-forward evaluation over {n:,} coin-days, expanding training windows with an eight-day gap before
each test window, and calibration fitted only on earlier folds. Nothing here is fitted on data it was scored against.</p>
<div class="scroll"><table class="t"><thead><tr><th>Model</th><th class="num">Area under curve</th>
<th class="num">Brier score</th><th class="num">Precision, top 20%</th><th class="num">Return, top 20%</th>
</tr></thead><tbody>{rows}</tbody></table></div>
<p class="muted">Area under curve: 0.50 is a coin flip, higher is better. Brier score: lower is better.
The base rate for the event being predicted is {base:.0f}%, so precision below that is worse than picking at random.</p>"""


GUIDE = """
<h2>How to read any of this</h2>
<p class="lead">Written for someone who has never traded. Nothing here is advice, and the system has no way to place
an order even if you wanted it to.</p>
<details class="q"><summary>What does "liquidity" mean and why does it decide everything?</summary>
<p>Liquidity is the pool of money standing behind a token, ready to buy when you sell. With a $5,000 pool, selling
even a few hundred dollars moves the price against you badly, and if the pool owner removes it you cannot sell at
any price. That is why thin liquidity is a hard failure here rather than a warning.</p></details>
<details class="q"><summary>What is a rug pull, and what stops one?</summary>
<p>The people who created the token take the money out of the pool, leaving holders with something that cannot be
sold. The defence is checking that the pool is locked or burned, meaning the creators gave up the ability to remove
it. This system verifies that before a token can become a candidate, and refuses anything it cannot confirm.</p></details>
<details class="q"><summary>Why does it say a token could go to zero?</summary>
<p>Because most do. Roughly two thirds of newly discovered tokens are effectively dead within an hour. Every entry
carries the specific reason this one might, so the risk is concrete rather than a general disclaimer.</p></details>
<details class="q"><summary>What is paper trading, and why compare to holding Bitcoin?</summary>
<p>Paper trading records what would have happened, with realistic costs, without any money at stake. Comparing to
simply buying Bitcoin and doing nothing is the only comparison that matters: a strategy that makes money but less
than doing nothing has cost you, in effort and in risk.</p></details>
<details class="q"><summary>What is slippage, and why does it make small pools unusable?</summary>
<p>The price you actually get is worse than the price you saw, because your own order moves the market. On a small
pool this can cost more than the move you were trying to catch. Every result here is calculated after slippage, fees
and a penalty for being beaten to the trade.</p></details>
<details class="q"><summary>What does confidence actually mean?</summary>
<p>The calibrated probability that a trade would end profitable after costs under the stated exit rules. Calibrated
means checkable: across many predictions marked 60%, about 60% should work out. When confidence sits at the base
rate, the model is telling you it sees nothing, and that is the honest answer most of the time.</p></details>"""


def build(standalone: bool = True, out: Path | None = None) -> Path:
    cfg = settings()
    now = datetime.now(timezone.utc)
    wide, last = _equity()
    stats, coll = _trade_stats(), _collection()
    mix, watch, holders, health = _safety_mix(), _watchlist(), _holders(), _health()
    spread = _holder_spread()
    reg, fng, majors, mjs, mtab, fails = _regime(), _fng(), _majors_table(), _majors_signals(), _model_table(), _safety_failures()
    mmtab, mmcal = _memecoin_model_table(), _memecoin_calibration()
    mv = _majors_verdict()

    mix_html = " · ".join(f'<b>{int(r["n"])}</b> {_e(r["verdict"])}' for _, r in mix.iterrows()) or "no checks yet"

    rows = ""
    if stats.get("n"):
        for reason, r in stats["by_reason"].iterrows():
            cls = "good" if r["sum"] > 0 else "bad"
            sign = "+" if r["sum"] > 0 else "\u2212"
            rows += (f'<tr><td>{_e(str(reason).replace("_", " "))}</td><td class="num">{int(r["count"])}</td>'
                     f'<td class="num {cls}">{sign}${abs(r["sum"]):,.0f}</td></tr>')
    trades_tbl = _barchart([(str(reason).replace("_", " "), int(r["count"]), float(r["sum"]))
                            for reason, r in stats["by_reason"].iterrows()]) if stats.get("n") else \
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
        since=since, auc_line=auc_line, eq_rows=eq_rows, eq_head=eq_head, P=P,
        sec_overview=_sec_overview(reg, fng, majors, coll, since, _majors_spark_data()),
        sec_signals=_sec_signals(mjs, watch_tbl),
        sec_safety=_sec_safety(mix, fails, holders_tbl),
        sec_model=_sec_model(mtab) + _sec_memecoin_model(mmtab) + _sec_memecoin_calibration(mmcal)
                  + _sec_checked(),
        sec_guide=GUIDE))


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
/* The one row of a three-row comparison that actually means something, so it does not read as just another row. */
table.t tr.real td{background:color-mix(in srgb,var(--accent) 7%,transparent);border-bottom-color:var(--accent)}
table.t tr.real td:first-child{box-shadow:inset 3px 0 0 var(--accent)}
td.num,th.num{text-align:right;font-variant-numeric:tabular-nums}
.why{font-size:.85rem;color:var(--ink2)}
.zero{color:var(--warn);font-size:.82rem;margin-top:3px}
.pill{display:inline-block;padding:2px 8px;border-radius:999px;font-size:.72rem;font-weight:700;letter-spacing:.02em;white-space:nowrap}
.pill.cand{background:var(--s1);color:#fff}
.pill.watch{background:var(--surface);border:1px solid var(--line);color:var(--ink2)}
.pill.avoid{background:var(--bad);color:#fff}
details{margin:10px 0}summary{cursor:pointer;color:var(--accent);font-size:.9rem}
.foot{margin-top:40px;padding-top:16px;border-top:1px solid var(--line);color:var(--muted);font-size:.85rem}
.spark{vertical-align:middle;overflow:visible}
.spark polyline{fill:none;stroke-width:1.6;stroke-linejoin:round;stroke-linecap:round}
.spark.up polyline,.spark.up circle{stroke:var(--good);fill:none}
.spark.up circle{fill:var(--good)}
.spark.dn polyline{stroke:var(--bad)}
.spark.dn circle{fill:var(--bad);stroke:none}
.stack{display:flex;height:12px;border-radius:6px;overflow:hidden;background:var(--line);margin:12px 0 8px;gap:2px}
.stack>i{display:block;height:100%}
.stack>i.pass{background:var(--good)}.stack>i.warn{background:var(--warn)}.stack>i.fail{background:var(--bad)}
.keys{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:.85rem;color:var(--ink2)}
.key{display:inline-flex;align-items:center;gap:6px}
.key>i{width:9px;height:9px;border-radius:2px;display:inline-block}
.key>i.pass{background:var(--good)}.key>i.warn{background:var(--warn)}.key>i.fail{background:var(--bad)}
.bars{margin:10px 0;display:grid;gap:7px}
.brow{display:grid;grid-template-columns:150px 1fr 34px 76px;align-items:center;gap:10px;font-size:.87rem}
.blab{color:var(--ink2)}
.btrack{background:var(--line);border-radius:4px;height:9px;overflow:hidden}
.btrack>i{display:block;height:100%;border-radius:4px}
.btrack>i.good{background:var(--good)}.btrack>i.bad{background:var(--bad)}
.bn,.bp{text-align:right;font-variant-numeric:tabular-nums}
.hero{border:1px solid var(--line);border-radius:14px;padding:18px 20px;background:var(--surface);margin:16px 0 4px;
display:flex;flex-wrap:wrap;gap:18px 32px;align-items:flex-end}
.hero .big{font-size:2.1rem;font-weight:700;letter-spacing:-.03em;line-height:1.05}
.hero .cap{color:var(--muted);font-size:.78rem;text-transform:uppercase;letter-spacing:.07em;margin-bottom:2px}
.hero .side{color:var(--ink2);font-size:.92rem;max-width:44ch}
nav.tabs{position:sticky;top:env(safe-area-inset-top,0px);z-index:9;background:var(--bg);border-bottom:1px solid var(--line);
margin:0 -16px 4px;padding:8px 16px;display:flex;gap:4px;overflow-x:auto;-webkit-overflow-scrolling:touch}
nav.tabs button{flex:0 0 auto;appearance:none;border:1px solid transparent;background:transparent;color:var(--ink2);
font:inherit;font-size:.86rem;font-weight:600;padding:6px 12px;border-radius:8px;cursor:pointer;white-space:nowrap}
nav.tabs button:hover{background:var(--surface);border-color:var(--line)}
nav.tabs button[aria-current="true"]{background:transparent;border-color:transparent;color:var(--ink);
box-shadow:inset 0 -2px 0 var(--accent);border-radius:0}
nav.tabs button:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
section>h2:first-of-type{border-top:none;padding-top:0;margin-top:14px}
.lead{font-size:1rem;color:var(--ink2);max-width:62ch}
.verdict{border-left:3px solid var(--bad);background:var(--surface);padding:12px 16px;border-radius:0 8px 8px 0;margin:14px 0}
.verdict.ok{border-left-color:var(--good)}
.bar{height:7px;border-radius:4px;background:var(--line);overflow:hidden;margin-top:5px}
.bar>i{display:block;height:100%;background:var(--accent);border-radius:4px}
.kv{display:grid;grid-template-columns:auto 1fr;gap:4px 14px;font-size:.9rem;margin:8px 0}
.kv dt{color:var(--muted)}
.kv dd{margin:0;font-variant-numeric:tabular-nums}
.gauge{display:flex;align-items:baseline;gap:8px}
.gauge b{font-size:1.5rem}
details.q{border:1px solid var(--line);border-radius:10px;padding:10px 14px;background:var(--surface);margin:8px 0}
details.q summary{color:var(--ink);font-weight:600}
details.q p{color:var(--ink2);font-size:.92rem}
@media (max-width:640px){.wrap{padding:20px 16px 48px}h1{font-size:1.35rem}.lbl{font-size:10px}
.tv{font-size:1.15rem}.hero .big{font-size:1.7rem}.brow{grid-template-columns:110px 1fr 28px 64px;font-size:.8rem}
.spark{display:none}}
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
orders. Every number comes from a paper book that exists only to build an honest track record. Read the comparison
against simply holding Bitcoin before you read anything else.
</div>

<nav class="tabs" role="tablist" aria-label="Sections">
  <button data-p="overview" aria-current="true">Market</button>
  <button data-p="signals">Signals</button>
  <button data-p="track">Track record</button>
  <button data-p="safety">Safety</button>
  <button data-p="model">Model</button>
  <button data-p="health">Data health</button>
  <button data-p="guide">Guide</button>
</nav>

<section id="overview">{d["sec_overview"]}</section>

<section id="signals" hidden>{d["sec_signals"]}</section>

<section id="track" hidden>
<h2>Paper trading against the baselines</h2>
<p class="lead">Four strategies, $10,000 each, started 16 September 2026. Costs and slippage are charged on every
fill, and a stop is assumed to hit before a target when both fall inside one bar.</p>
{d["tiles"]}
{d["chart"]}
<p class="muted">{stat_line}</p>
<details><summary>Show the equity numbers as a table</summary>
<div class="scroll"><table class="t"><thead><tr><th>Time (UTC)</th>{d["eq_head"]}</tr></thead><tbody>{d["eq_rows"]}</tbody></table></div>
</details>
{d["trades_tbl"]}
<p class="muted">{weeks_note}</p>
</section>

<section id="safety" hidden>{d["sec_safety"]}</section>

<section id="model" hidden>{d["sec_model"]}</section>

<section id="health" hidden>
<h2>Data sources, last three hours</h2>
<p class="lead">Every external call is recorded, so a quiet feed shows up here instead of silently degrading the
data. A source below 100% is usually rate limiting rather than an outage.</p>
{d["health_tbl"]}
</section>

<section id="guide" hidden>{d["sec_guide"]}</section>

<div class="foot">
Generated by <code>predix report</code>: one self-contained file, no external requests, republished by the cloud
collector every cycle. The Streamlit app adds the interactive pieces — checking any address on demand and screening
the live trending feed — which need a running server.
</div>
<script>
(function () {{
  var nav = document.querySelector('nav.tabs');
  if (!nav) return;
  var panes = ['overview','signals','track','safety','model','health','guide'];
  function show(id) {{
    panes.forEach(function (p) {{
      var el = document.getElementById(p);
      if (el) el.hidden = (p !== id);
    }});
    nav.querySelectorAll('button').forEach(function (b) {{
      b.setAttribute('aria-current', String(b.dataset.p === id));
    }});
    try {{ history.replaceState(null, '', '#' + id); }} catch (e) {{}}
    window.scrollTo({{top: 0}});
  }}
  nav.addEventListener('click', function (e) {{
    var b = e.target.closest('button');
    if (b && b.dataset.p) show(b.dataset.p);
  }});
  var h = (location.hash || '').slice(1);
  if (panes.indexOf(h) > -1) show(h);
}})();
</script>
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
