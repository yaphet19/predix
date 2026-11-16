"""The 3D dashboard: the paper book against its baselines as an orbitable scene.

Two views of the same book. "The race" draws each strategy's equity as a ribbon running through time, side by side,
so the gap between the system and simply holding Bitcoin is a physical distance. "Every trade" stands each closed
trade up as a bar in the lane of whatever closed it, so the forest of losing bars in the liquidity-collapse lane is
visible without reading a number.

3D is used because it was asked for, and it is kept honest: every figure the scene shows also appears as plain
text or a table on the same page, the hover reads exact values, and nothing is encoded by depth alone.

`build()` reads whatever database the process is pointed at. The page is one self-contained file; three.js is the
only thing loaded from a CDN.
"""
from __future__ import annotations

import html
import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from .core import db
from .core.config import DATA_DIR

OUT = DATA_DIR / "site" / "3d.html"

# Entity -> label and colour slot. Colour follows the entity, never its rank, so these stay fixed.
SERIES = [
    ("memecoin_rules", "The system", "--s1"),
    ("hold_btc", "Hold Bitcoin", "--s2"),
    ("ew_top10", "Top-10 basket", "--s3"),
    ("system_majors", "Majors module", "--s4"),
]
REASONS = {
    "liquidity_drop": "Liquidity collapsed",
    "liquidity_gone": "Liquidity gone",
    "stop": "Stop-loss",
    "time_stop": "Time limit",
    "take_profit_half": "Took profit",
    "trailing_stop": "Trailing stop",
}

# Findings from the research log (docs/research/03_go_no_go.md). Static because they are dated measurements, not
# live values: the dense 5-minute data they need stopped on 21 Sep, and the cloud collector samples too sparsely
# (median 4.6 hours between looks at a token) to re-measure them.
MODEL_ROWS = [
    ("3 hours", "0.740", "71.6%", "+20.5%"),
    ("6 hours", "0.702", "59.7%", "+10.6%"),
    ("12 hours", "0.635", "42.6%", "−1.7%"),
]


def _q(sql: str, params: list | None = None) -> pd.DataFrame:
    try:
        return db.query(sql, params or [])
    except Exception:
        return pd.DataFrame()


def _int(df: pd.DataFrame, col: str) -> int:
    """First value of `col` as an int. An aggregate over no rows comes back NaN, which is truthy, so `or 0` won't do."""
    if df.empty or pd.isna(df[col].iloc[0]):
        return 0
    return int(df[col].iloc[0])


def _ms(ts) -> int:
    return int(pd.Timestamp(ts).timestamp() * 1000)


def data() -> dict:
    """Everything the page draws, as plain JSON-able values."""
    eq = _q("SELECT ts, strategy, equity FROM paper_equity ORDER BY ts")
    start = 10_000.0
    st = _q("SELECT max(start_capital) AS c FROM paper_state")
    if not st.empty and pd.notna(st["c"].iloc[0]):
        start = float(st["c"].iloc[0])

    series, ts = [], []
    if not eq.empty:
        wide = eq.pivot_table(index="ts", columns="strategy", values="equity", aggfunc="last").ffill().bfill()
        ts = [_ms(t) for t in wide.index]
        for key, label, tok in SERIES:
            if key in wide.columns:
                v = [round(float(x), 2) for x in wide[key]]
                series.append(dict(key=key, label=label, tok=tok, v=v, last=v[-1], ret=v[-1] / start - 1))

    tr = _q("""SELECT symbol, entry_time, exit_time, pnl_usd, exit_reason FROM paper_trades
               WHERE module = 'memecoin' AND exit_time IS NOT NULL AND pnl_usd IS NOT NULL ORDER BY exit_time""")
    trades, by_reason = [], []
    if not tr.empty:
        for r in tr.itertuples():
            trades.append(dict(s=str(r.symbol or "?")[:16], t=_ms(r.exit_time), p=round(float(r.pnl_usd), 2),
                               r=str(r.exit_reason),
                               h=round((r.exit_time - r.entry_time).total_seconds() / 3600, 1)))
        g = tr.groupby("exit_reason")["pnl_usd"].agg(["count", "sum"]).sort_values("sum")
        by_reason = [dict(key=k, label=REASONS.get(k, k.replace("_", " ")), n=int(x["count"]), net=float(x["sum"]))
                     for k, x in g.iterrows()]

    n = len(trades)
    wins = sum(1 for t in trades if t["p"] > 0)
    coll = _q("SELECT count(*) AS n, count(DISTINCT address) AS tok FROM token_snapshots")
    saf = _q("SELECT count(*) AS n, sum((verdict = 'FAIL')::int) AS f FROM safety_checks")
    return dict(
        start=start, ts=ts, series=series, trades=trades, by_reason=by_reason,
        reasons=[dict(key=b["key"], label=b["label"]) for b in by_reason],
        n=n, wins=wins, net=sum(t["p"] for t in trades),
        snaps=_int(coll, "n"), tokens=_int(coll, "tok"), checks=_int(saf, "n"), fails=_int(saf, "f"),
    )


def _money(v: float) -> str:
    return f"−${abs(v):,.0f}" if v < 0 else f"${v:,.0f}"


def _pct(v: float) -> str:
    return f"{'+' if v >= 0 else '−'}{abs(v) * 100:.1f}%"


def _tiles(d: dict) -> str:
    out = ""
    for s in d["series"]:
        flat = abs(s["ret"]) < 5e-4
        cls = "flat" if flat else ("up" if s["ret"] > 0 else "down")
        note = "never opened a trade" if flat and s["key"] == "system_majors" else f"from {_money(d['start'])}"
        out += (f'<div class="tile"><div class="tl"><i style="background:var({s["tok"]})"></i>{html.escape(s["label"])}</div>'
                f'<div class="tv">{_money(s["last"])}</div>'
                f'<div class="td {cls}">{"0.0%" if flat else _pct(s["ret"])} <span>{note}</span></div></div>')
    return out


def _reason_bars(d: dict) -> str:
    if not d["by_reason"]:
        return '<p class="muted">No closed trades yet.</p>'
    top = max(abs(b["net"]) for b in d["by_reason"]) or 1.0
    rows = ""
    for b in d["by_reason"]:
        w = abs(b["net"]) / top * 50
        side = "neg" if b["net"] < 0 else "pos"
        rows += (f'<div class="rb"><div class="rl">{html.escape(b["label"])}<span>{b["n"]} trades</span></div>'
                 f'<div class="rt"><b class="{side}" style="width:{w:.1f}%"></b></div>'
                 f'<div class="rv {side}">{"+" if b["net"] >= 0 else ""}{_money(b["net"])}</div></div>')
    return rows


def _equity_table(d: dict) -> str:
    if not d["ts"]:
        return ""
    idx = sorted(set(list(range(0, len(d["ts"]), max(len(d["ts"]) // 9, 1))) + [len(d["ts"]) - 1]))
    head = "".join(f"<th>{html.escape(s['label'])}</th>" for s in d["series"])
    rows = ""
    for i in idx:
        day = datetime.fromtimestamp(d["ts"][i] / 1000, tz=timezone.utc).strftime("%d %b")
        rows += f"<tr><td>{day}</td>" + "".join(f"<td>{_money(s['v'][i])}</td>" for s in d["series"]) + "</tr>"
    return f'<div class="scroll"><table><thead><tr><th>Date</th>{head}</tr></thead><tbody>{rows}</tbody></table></div>'


def build(standalone: bool = True, out: Path | None = None) -> Path:
    d = data()
    now = datetime.now(timezone.utc)
    sysr = next((s for s in d["series"] if s["key"] == "memecoin_rules"), None)
    btc = next((s for s in d["series"] if s["key"] == "hold_btc"), None)
    span = ""
    if d["ts"]:
        a, b = (datetime.fromtimestamp(t / 1000, tz=timezone.utc) for t in (d["ts"][0], d["ts"][-1]))
        span = f"{a.strftime('%d %b')} to {b.strftime('%d %b %Y')}"
    if sysr and btc:
        gap = (btc["ret"] - sysr["ret"]) * 100
        verb = "lost" if sysr["ret"] < 0 else "made"
        bverb = "lost" if btc["ret"] < 0 else "made"
        lead = (f"The system {verb} {abs(sysr['ret']) * 100:.1f}% of its paper money. Holding Bitcoin and doing nothing "
                f"{bverb} {abs(btc['ret']) * 100:.1f}%. "
                + (f"That is {gap:.1f} points worse than doing nothing, so it is not good enough to follow."
                   if gap > 0 else f"That is {abs(gap):.1f} points better than doing nothing."))
    else:
        lead = "The paper book has no marks yet."
    win = f"{d['wins'] / d['n'] * 100:.0f}%" if d["n"] else "0%"
    fail = f"{d['fails'] / d['checks'] * 100:.0f}%" if d["checks"] else "0%"
    model_rows = "".join(f"<tr><td>{h}</td><td>{a}</td><td>{p}</td><td>{r}</td></tr>" for h, a, p, r in MODEL_ROWS)
    payload = json.dumps(d, separators=(",", ":")).replace("</", "<\\/")

    body = (PAGE.replace("__SPAN__", span).replace("__LEAD__", html.escape(lead))
            .replace("__TILES__", _tiles(d)).replace("__BARS__", _reason_bars(d))
            .replace("__TABLE__", _equity_table(d)).replace("__MODEL__", model_rows)
            .replace("__N__", f"{d['n']:,}").replace("__WIN__", win).replace("__NET__", _money(d["net"]))
            .replace("__SNAPS__", f"{d['snaps']:,}").replace("__TOKENS__", f"{d['tokens']:,}")
            .replace("__CHECKS__", f"{d['checks']:,}").replace("__FAIL__", fail)
            .replace("__NOW__", now.strftime("%d %b %Y, %H:%M UTC")).replace("__DATA__", payload))
    head = ('<title>Predix 3D</title>\n<meta name="claude:viewport-fit-sides" content="cover">\n'
            '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&'
            'family=IBM+Plex+Sans:wght@400;500;600&display=swap">\n')
    doc = (f'<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
           f'<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n{head}</head>'
           f'<body>{body}</body></html>') if standalone else head + body
    out = out or OUT
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc, encoding="utf-8")
    return out


PAGE = r"""<style>
/* Layout: one dark instrument panel. Verdict and four figures first, the orbitable scene as the centrepiece,
   then the two flat readouts that explain it. Single dark look by choice: the scene is lit like a terminal. */
:root{color-scheme:dark;--bg:#0b111c;--stage:#0e1522;--panel:#131c2c;--line:#243049;--ink:#eef2f8;--ink2:#b6c0d4;
--muted:#8390a8;--s1:#3987e5;--s2:#d95926;--s3:#199e70;--s4:#c98500;--good:#3dbd85;--bad:#e66767;
--sans:"IBM Plex Sans",system-ui,-apple-system,"Segoe UI",sans-serif;--mono:"IBM Plex Mono",ui-monospace,Menlo,monospace}
*{box-sizing:border-box}
body{background:var(--bg);color:var(--ink);font-family:var(--sans);font-size:15px;line-height:1.5}
.wrap{max-width:1180px;margin:0 auto;padding-block:28px 48px;padding-left:max(16px,env(safe-area-inset-left,0px));
padding-right:max(16px,env(safe-area-inset-right,0px));display:flex;flex-direction:column;gap:22px}
.top{display:flex;flex-wrap:wrap;gap:10px 18px;align-items:baseline;justify-content:space-between}
h1{font-size:1.5rem;font-weight:600;margin:0;letter-spacing:-.01em}
h1 span{color:var(--muted);font-weight:400;font-size:.95rem;margin-left:10px}
.chip{font-family:var(--mono);font-size:.72rem;letter-spacing:.08em;text-transform:uppercase;color:var(--bad);
border:1px solid var(--bad);border-radius:999px;padding:4px 12px;white-space:nowrap}
.lead{font-size:1.14rem;line-height:1.45;max-width:62ch;margin:0;color:var(--ink);text-wrap:balance}
.tiles{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:1px;background:var(--line);
border:1px solid var(--line);border-radius:10px;overflow:hidden}
.tile{background:var(--panel);padding:14px 16px;min-width:0}
.tl{font-size:.8rem;color:var(--ink2);display:flex;align-items:center;gap:8px}
.tl i{width:10px;height:10px;border-radius:2px;flex:none}
.tv{font-family:var(--mono);font-size:1.6rem;font-weight:500;font-variant-numeric:tabular-nums;margin-top:4px}
.td{font-family:var(--mono);font-size:.82rem;font-variant-numeric:tabular-nums}
.td span{font-family:var(--sans);color:var(--muted);margin-left:4px}
.up{color:var(--good)}.down{color:var(--bad)}.flat{color:var(--ink2)}
.scene{border:1px solid var(--line);border-radius:10px;background:var(--stage);overflow:hidden}
.bar{display:flex;flex-wrap:wrap;gap:10px;align-items:center;justify-content:space-between;padding:10px 12px;
border-bottom:1px solid var(--line)}
.tabs,.ctl{display:flex;gap:6px;flex-wrap:wrap}
button{font:500 .82rem var(--sans);color:var(--ink2);background:transparent;border:1px solid var(--line);
border-radius:6px;padding:6px 12px;cursor:pointer}
button:hover{color:var(--ink);border-color:var(--muted)}
button:focus-visible{outline:2px solid var(--s1);outline-offset:2px}
button[aria-selected="true"]{background:var(--ink);color:var(--bg);border-color:var(--ink)}
.ctl button{padding:6px 10px;font-family:var(--mono)}
#stage{position:relative;width:100%;aspect-ratio:16/9;max-width:100%;touch-action:pan-y;cursor:grab}
#stage.drag{cursor:grabbing}
#stage canvas{display:block;width:100%;height:100%}
#labels{position:absolute;inset:0;pointer-events:none;overflow:hidden}
.lab{position:absolute;left:0;top:0;white-space:nowrap;font-size:.74rem;color:var(--muted);will-change:transform}
.lab.tick{font-family:var(--mono);font-variant-numeric:tabular-nums}
.lab.end{color:var(--ink);font-weight:500;font-size:.8rem;display:flex;align-items:center;gap:6px;
background:color-mix(in srgb,var(--stage) 78%,transparent);padding:2px 6px;border-radius:4px}
.lab.end i{width:8px;height:8px;border-radius:2px}
.lab.end b{font-family:var(--mono);font-weight:500;font-variant-numeric:tabular-nums}
.lab.lane{color:var(--ink2)}
#tip{position:absolute;left:0;top:0;pointer-events:none;background:var(--panel);border:1px solid var(--line);
border-radius:8px;padding:8px 10px;font-size:.78rem;min-width:150px;box-shadow:0 8px 24px rgba(0,0,0,.45)}
#tip .th{color:var(--muted);font-family:var(--mono);font-size:.72rem;margin-bottom:4px}
#tip .tr{display:flex;align-items:center;gap:7px;justify-content:space-between}
#tip .tr span{display:flex;align-items:center;gap:6px;color:var(--ink2)}
#tip .tr i{width:8px;height:8px;border-radius:2px}
#tip .tr b{font-family:var(--mono);font-weight:500;font-variant-numeric:tabular-nums}
#nogl{padding:28px 18px;color:var(--ink2)}
.hint{padding:8px 12px;border-top:1px solid var(--line);color:var(--muted);font-size:.78rem}
.two{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:22px}
.card{border:1px solid var(--line);border-radius:10px;background:var(--panel);padding:16px 18px;min-width:0}
h2{font-size:1rem;font-weight:600;margin:0 0 4px}
.sub{color:var(--muted);font-size:.84rem;margin:0 0 14px;max-width:60ch}
.rb{display:grid;grid-template-columns:minmax(0,150px) minmax(0,1fr) 78px;gap:10px;align-items:center;padding:5px 0}
.rl{font-size:.84rem}.rl span{display:block;color:var(--muted);font-size:.72rem}
.rt{position:relative;height:14px;border-left:0}
.rt::before{content:"";position:absolute;left:50%;top:-3px;bottom:-3px;width:1px;background:var(--line)}
.rt b{position:absolute;top:0;bottom:0;display:block}
.rt b.neg{right:50%;background:var(--bad);border-radius:4px 0 0 4px}
.rt b.pos{left:50%;background:var(--good);border-radius:0 4px 4px 0}
.rv{font-family:var(--mono);font-size:.8rem;text-align:right;font-variant-numeric:tabular-nums}
.rv.neg{color:var(--bad)}.rv.pos{color:var(--good)}
.scroll{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:.84rem}
th{text-align:right;font-weight:500;color:var(--muted);font-size:.74rem;padding:6px 8px;border-bottom:1px solid var(--line)}
td{text-align:right;padding:6px 8px;border-bottom:1px solid var(--line);font-family:var(--mono);
font-variant-numeric:tabular-nums}
th:first-child,td:first-child{text-align:left;font-family:var(--sans)}
.facts{display:flex;flex-wrap:wrap;gap:6px 22px;color:var(--ink2);font-size:.84rem;margin:12px 0 0}
.facts b{font-family:var(--mono);font-weight:500;color:var(--ink)}
details{border:1px solid var(--line);border-radius:10px;background:var(--panel);padding:12px 18px}
summary{cursor:pointer;font-weight:500}
details[open] summary{margin-bottom:10px}
.muted{color:var(--muted)}
.foot{color:var(--muted);font-size:.8rem;max-width:75ch}
@media (max-width:820px){.tiles{grid-template-columns:repeat(2,minmax(0,1fr))}.two{grid-template-columns:minmax(0,1fr)}
#stage{aspect-ratio:4/5}.tv{font-size:1.3rem}.rb{grid-template-columns:minmax(0,110px) minmax(0,1fr) 70px}}
</style>
<div class="wrap">
<div class="top"><h1>Predix<span>paper trading, __SPAN__</span></h1><div class="chip">No-go &middot; advisory only</div></div>
<p class="lead">__LEAD__</p>
<div class="tiles">__TILES__</div>

<div class="scene">
  <div class="bar">
    <div class="tabs" role="tablist" aria-label="Scene">
      <button id="tab-race" role="tab" aria-selected="true">The race</button>
      <button id="tab-trades" role="tab" aria-selected="false">Every trade</button>
    </div>
    <div class="ctl">
      <button id="zoom-out" aria-label="Zoom out">&minus;</button>
      <button id="zoom-in" aria-label="Zoom in">+</button>
      <button id="spin" aria-pressed="true">Pause</button>
      <button id="reset">Reset view</button>
    </div>
  </div>
  <div id="stage"><div id="labels"></div><div id="tip" hidden></div>
    <div id="nogl" hidden>This browser could not start 3D graphics. Every figure in the scene is in the tiles above
    and the tables below.</div></div>
  <div class="hint" id="hint">Each ribbon is one way of holding $10,000. Height is what it is worth. Drag to turn, hover for exact values.</div>
</div>

<div class="two">
  <div class="card">
    <h2>Where the money went</h2>
    <p class="sub">Net result of all __N__ closed trades, grouped by what closed them. __WIN__ ended in profit; the total is __NET__.</p>
    __BARS__
  </div>
  <div class="card">
    <h2>What the prediction model can and cannot do</h2>
    <p class="sub">Measured on 21 Sep over 100 hours of five-minute data, on tokens the model had never seen. A score of 0.50 is a coin flip. It ranks tokens well a few hours ahead and is not connected to the trades above.</p>
    <div class="scroll"><table><thead><tr><th>Looking ahead</th><th>Ranking score</th><th>Top picks that rose</th><th>Their average return</th></tr></thead>
    <tbody>__MODEL__</tbody></table></div>
    <div class="facts"><span><b>__SNAPS__</b> price snapshots</span><span><b>__TOKENS__</b> tokens watched</span>
    <span><b>__CHECKS__</b> safety checks, <b>__FAIL__</b> failed</span></div>
  </div>
</div>

<details><summary>The same equity figures as a table</summary>__TABLE__</details>
<p class="foot">Predix never holds keys, connects to a wallet or places a trade. Every figure is paper money, after
fees and slippage. Generated __NOW__.</p>
</div>

<script type="application/json" id="px-data">__DATA__</script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
(function(){
var D=JSON.parse(document.getElementById('px-data').textContent);
var stage=document.getElementById('stage'),labels=document.getElementById('labels'),tip=document.getElementById('tip');
var css=function(n){return getComputedStyle(document.documentElement).getPropertyValue(n).trim();};
function fail(){document.getElementById('nogl').hidden=false;labels.hidden=true;}
if(!window.THREE||!D.ts.length){fail();return;}
var renderer;try{renderer=new THREE.WebGLRenderer({antialias:true});}catch(e){fail();return;}
var still=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
var BG=new THREE.Color(css('--stage')),LINE=new THREE.Color(css('--line')),GOOD=new THREE.Color(css('--good')),BAD=new THREE.Color(css('--bad'));
renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,2));renderer.setClearColor(BG);
stage.insertBefore(renderer.domElement,labels);
var scene=new THREE.Scene();scene.fog=new THREE.Fog(BG,34,70);
scene.add(new THREE.AmbientLight(0xffffff,.75));var sun=new THREE.DirectionalLight(0xffffff,.6);sun.position.set(6,12,10);scene.add(sun);
var cam=new THREE.PerspectiveCamera(34,16/9,.1,200);
var HOME={az:-.62,pol:1.12,rad:22},O={az:HOME.az,pol:HOME.pol,rad:HOME.rad},TARGET=new THREE.Vector3(0,1.9,0);
var XW=8,YH=5,gA=new THREE.Group(),gB=new THREE.Group();scene.add(gA);scene.add(gB);gB.visible=false;
var L=[],cur='race';
function lab(html,cls,p,view,node){var el=document.createElement('div');el.className='lab '+cls;
  if(node)el.appendChild(node);else el.textContent=html;labels.appendChild(el);
  L.push({el:el,p:new THREE.Vector3(p[0],p[1],p[2]),view:view,left:cls.indexOf('end')>=0,right:cls.indexOf('right')>=0});return el;}
function money(v){var s=Math.abs(v).toLocaleString('en-US',{maximumFractionDigits:0});return (v<0?'−$':'$')+s;}
function pct(v){return (v>=0?'+':'−')+Math.abs(v*100).toFixed(1)+'%';}
function day(t){return new Date(t).toLocaleDateString('en-GB',{day:'numeric',month:'short',timeZone:'UTC'});}
function segs(pts,col,op){var g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pts,3));
  return new THREE.LineSegments(g,new THREE.LineBasicMaterial({color:col,transparent:true,opacity:op}));}

/* ---------- shared time scale ---------- */
var T0=D.ts[0],T1=D.ts[D.ts.length-1],X=function(t){return (t-T0)/(T1-T0||1)*2*XW-XW;};
var months=[];(function(){var d=new Date(T0);d=new Date(Date.UTC(d.getUTCFullYear(),d.getUTCMonth()+1,1));
  while(d.getTime()<T1){months.push(d.getTime());d=new Date(Date.UTC(d.getUTCFullYear(),d.getUTCMonth()+1,1));}})();

/* ---------- view A: the race ---------- */
var all=[];D.series.forEach(function(s){all=all.concat(s.v);});all.push(D.start);
var lo=Math.floor(Math.min.apply(null,all)/1000)*1000,hi=Math.ceil(Math.max.apply(null,all)/1000)*1000;
if(hi===lo)hi=lo+1000;
var Y=function(v){return (v-lo)/(hi-lo)*YH;},NS=D.series.length,GAP=1.7,HALF=.52;
var Z=function(i){return ((NS-1)/2-i)*GAP;},ZB=Z(NS-1)-1.1,ZF=Z(0)+1.1;
var grow=[],walls=[];
D.series.forEach(function(s,i){
  var col=new THREE.Color(css(s.tok)),z=Z(i),n=s.v.length,top=[],wall=[],line=[],ti=[],wi=[];
  for(var k=0;k<n;k++){var x=X(D.ts[k]),y=Y(s.v[k]);
    top.push(x,y,z+HALF,x,y,z-HALF);wall.push(x,y,z+HALF,x,0,z+HALF,x,y,z-HALF,x,0,z-HALF);line.push(x,y+.01,z+HALF);
    if(k<n-1){var a=k*2;ti.push(a,a+2,a+1,a+1,a+2,a+3);var b=k*4;wi.push(b,b+1,b+4,b+1,b+5,b+4,b+2,b+6,b+3,b+3,b+6,b+7);}}
  var gt=new THREE.BufferGeometry();gt.setAttribute('position',new THREE.Float32BufferAttribute(top,3));gt.setIndex(ti);
  var gw=new THREE.BufferGeometry();gw.setAttribute('position',new THREE.Float32BufferAttribute(wall,3));gw.setIndex(wi);
  var gl=new THREE.BufferGeometry();gl.setAttribute('position',new THREE.Float32BufferAttribute(line,3));
  var mt=new THREE.Mesh(gt,new THREE.MeshBasicMaterial({color:col,side:THREE.DoubleSide,transparent:true,opacity:.92}));
  var mw=new THREE.Mesh(gw,new THREE.MeshBasicMaterial({color:col,side:THREE.DoubleSide,transparent:true,opacity:.26,depthWrite:false}));
  var ml=new THREE.Line(gl,new THREE.LineBasicMaterial({color:col.clone().lerp(new THREE.Color(0xffffff),.35)}));
  gA.add(mw);gA.add(mt);gA.add(ml);walls.push(mw);grow.push({t:gt,w:gw,l:gl,n:n});
  var node=document.createDocumentFragment(),sw=document.createElement('i');sw.style.background=css(s.tok);
  var nm=document.createElement('span');nm.textContent=s.label;var bv=document.createElement('b');bv.textContent=Math.abs(s.ret)<5e-4?'0.0%':pct(s.ret);
  node.appendChild(sw);node.appendChild(nm);node.appendChild(bv);
  lab('', 'end',[XW+.25,Y(s.last),z],'race',node);
});
(function(){var g=[];var tk=stage.clientWidth<520?2000:1000;for(var v=lo;v<=hi;v+=1000){var y=Y(v);g.push(-XW,y,ZB,XW,y,ZB);if((v-lo)%tk===0)lab(money(v),'tick',[-XW-.9,y,ZB],'race');}
  months.forEach(function(m){var x=X(m);g.push(x,0,ZB,x,0,ZF,x,0,ZB,x,YH,ZB);
    lab(new Date(m).toLocaleDateString('en-GB',{month:'short',timeZone:'UTC'}),'tick',[x,0,ZF+.7],'race');});
  g.push(-XW,0,ZB,XW,0,ZB,-XW,0,ZF,XW,0,ZF,-XW,0,ZB,-XW,0,ZF,XW,0,ZB,XW,0,ZF,-XW,0,ZB,-XW,YH,ZB);
  gA.add(segs(g,LINE,.9));
  var ys=Y(D.start),pl=new THREE.Mesh(new THREE.PlaneGeometry(2*XW,ZF-ZB),new THREE.MeshBasicMaterial({color:0xffffff,transparent:true,opacity:.05,side:THREE.DoubleSide,depthWrite:false}));
  pl.rotation.x=-Math.PI/2;pl.position.set(0,ys,(ZB+ZF)/2);gA.add(pl);
  gA.add(segs([-XW,ys,ZB,XW,ys,ZB,-XW,ys,ZF,XW,ys,ZF,-XW,ys,ZB,-XW,ys,ZF,XW,ys,ZB,XW,ys,ZF],new THREE.Color(0xffffff),.35));
  lab('Start '+money(D.start),'lane',[-XW,ys+.25,ZF],'race');})();
var mark=segs([0,0,ZB,0,YH,ZB,0,0,ZB,0,0,ZF,0,0,ZF,0,YH,ZF,0,YH,ZB,0,YH,ZF],new THREE.Color(0xffffff),.55);mark.visible=false;gA.add(mark);

/* ---------- view B: every trade ---------- */
var NR=D.reasons.length,RZ={},LG=1.5,ZERO=2.3,PH=3.2,bars=[];
var pmax=1;D.trades.forEach(function(t){pmax=Math.max(pmax,Math.abs(t.p));});
D.reasons.forEach(function(r,i){RZ[r.key]=(i-(NR-1)/2)*LG;lab(r.label,'lane right',[-XW-.35,ZERO,RZ[r.key]],'trades');});
(function(){var zb=-(NR-1)/2*LG-.9,zf=(NR-1)/2*LG+.9,g=[];
  D.reasons.forEach(function(r){var z=RZ[r.key];g.push(-XW,ZERO,z,XW,ZERO,z);});
  months.forEach(function(m){var x=X(m);g.push(x,ZERO,zb,x,ZERO,zf);
    lab(new Date(m).toLocaleDateString('en-GB',{month:'short',timeZone:'UTC'}),'tick',[x,ZERO,zf+.6],'trades');});
  g.push(-XW,ZERO,zb,XW,ZERO,zb,-XW,ZERO,zf,XW,ZERO,zf,-XW,ZERO,zb,-XW,ZERO,zf,XW,ZERO,zb,XW,ZERO,zf);
  gB.add(segs(g,LINE,.9));
  var step=pmax>150?100:50;for(var v=-Math.floor(pmax/step)*step;v<=pmax;v+=step){if(!v)continue;
    lab((v>0?'+':'')+money(v),'tick',[XW+1.3,ZERO+v/pmax*PH,zb],'trades');
    gB.add(segs([-XW,ZERO+v/pmax*PH,zb,XW,ZERO+v/pmax*PH,zb],LINE,.5));}
  lab('$0','tick',[XW+1.3,ZERO,zb],'trades');
  var box=new THREE.BoxGeometry(.13,1,.62);
  D.trades.forEach(function(t){var h=Math.max(Math.abs(t.p)/pmax*PH,.03),c=t.p>0?GOOD:BAD;
    var m=new THREE.Mesh(box,new THREE.MeshLambertMaterial({color:c.clone()}));
    m.position.set(X(Math.min(Math.max(t.t,T0),T1)),ZERO+(t.p>0?h/2:-h/2),RZ[t.r]||0);m.scale.y=h;
    m.userData={t:t,h:h,c:c};gB.add(m);bars.push(m);});})();

/* ---------- camera, labels, loop ---------- */
function place(){var s=Math.sin(O.pol);cam.position.set(TARGET.x+O.rad*s*Math.sin(O.az),TARGET.y+O.rad*Math.cos(O.pol),TARGET.z+O.rad*s*Math.cos(O.az));cam.lookAt(TARGET);}
var W=1,H=1,v3=new THREE.Vector3();
function size(){W=stage.clientWidth;H=stage.clientHeight;if(!W||!H)return;renderer.setSize(W,H,false);cam.aspect=W/H;
  HOME.rad=W/H<1?40:22;if(!touched)O.rad=HOME.rad;cam.updateProjectionMatrix();}
function putLabels(){var ends=[];for(var i=0;i<L.length;i++){var l=L[i];if(l.view!==cur){l.el.style.visibility='hidden';continue;}
  v3.copy(l.p).project(cam);if(v3.z>1){l.el.style.visibility='hidden';continue;}
  var x=(v3.x+1)/2*W,y=(1-v3.y)/2*H-9,w=l.el.offsetWidth;
  if(l.left)x=Math.min(x,W-w-4);else if(l.right)x=Math.max(2,x-w);else x=Math.max(2,Math.min(x-w/2,W-w-2));
  l.el.style.visibility='visible';l.x=x;l.y=y;if(l.left)ends.push(l);else l.el.style.transform='translate('+x.toFixed(1)+'px,'+y.toFixed(1)+'px)';}
  /* end labels share a column, so push them apart rather than let two names overprint */
  ends.sort(function(a,b){return a.y-b.y;});for(var j=1;j<ends.length;j++)if(ends[j].y-ends[j-1].y<22)ends[j].y=ends[j-1].y+22;
  var xm=Infinity;ends.forEach(function(e){xm=Math.min(xm,e.x);});
  ends.forEach(function(e){e.el.style.transform='translate('+xm.toFixed(1)+'px,'+e.y.toFixed(1)+'px)';});}
var spin=!still,touched=false,t0=performance.now(),prog=still?1:0,bprog=1,sway=0;
function setGrow(p){grow.forEach(function(g){var k=Math.max(1,Math.round((g.n-1)*p));g.t.setDrawRange(0,k*6);g.w.setDrawRange(0,k*12);g.l.setDrawRange(0,k+1);});}
function frame(now){
  if(prog<1){prog=Math.min(1,(now-t0)/1600);setGrow(1-Math.pow(1-prog,3));}
  if(bprog<1){bprog=Math.min(1,bprog+.04);var e=1-Math.pow(1-bprog,3);bars.forEach(function(m){var h=m.userData.h*e;m.scale.y=Math.max(h,.001);m.position.y=ZERO+(m.userData.t.p>0?h/2:-h/2);});}
  if(spin&&!dragging){sway+=.004;O.az=HOME.az+Math.sin(sway)*.38;}
  place();renderer.render(scene,cam);putLabels();requestAnimationFrame(frame);}

/* ---------- interaction ---------- */
var dragging=false,px=0,py=0,moved=0,ray=new THREE.Raycaster(),m2=new THREE.Vector2(),hot=null;
function showTip(ex,ey){tip.hidden=false;var r=stage.getBoundingClientRect(),x=ex-r.left+14,y=ey-r.top+14;
  x=Math.min(x,W-tip.offsetWidth-6);y=Math.min(y,H-tip.offsetHeight-6);tip.style.transform='translate('+x+'px,'+y+'px)';}
function row(tok,name,val){var d=document.createElement('div');d.className='tr';var s=document.createElement('span');
  if(tok){var i=document.createElement('i');i.style.background=tok;s.appendChild(i);}s.appendChild(document.createTextNode(name));
  var b=document.createElement('b');b.textContent=val;d.appendChild(s);d.appendChild(b);return d;}
function head(t){tip.textContent='';var h=document.createElement('div');h.className='th';h.textContent=t;tip.appendChild(h);}
function clearHot(){if(hot){hot.material.color.copy(hot.userData.c);hot=null;}mark.visible=false;tip.hidden=true;}
function hover(e){var r=stage.getBoundingClientRect();m2.set((e.clientX-r.left)/W*2-1,-((e.clientY-r.top)/H)*2+1);ray.setFromCamera(m2,cam);
  if(cur==='race'){var hit=ray.intersectObjects(walls.concat(gA.children.filter(function(c){return c.isMesh;})))[0];
    if(!hit){clearHot();return;}
    var t=T0+(hit.point.x+XW)/(2*XW)*(T1-T0),a=0,b=D.ts.length-1;while(b-a>1){var mid=(a+b)>>1;if(D.ts[mid]<t)a=mid;else b=mid;}
    var k=(t-D.ts[a]<D.ts[b]-t)?a:b;mark.position.x=X(D.ts[k]);mark.visible=true;head(day(D.ts[k]));
    D.series.forEach(function(s){tip.appendChild(row(css(s.tok),s.label,money(s.v[k])));});showTip(e.clientX,e.clientY);
  }else{var hb=ray.intersectObjects(bars)[0];
    if(!hb){clearHot();return;}
    if(hot!==hb.object){if(hot)hot.material.color.copy(hot.userData.c);hot=hb.object;hot.material.color.copy(hot.userData.c).lerp(new THREE.Color(0xffffff),.45);}
    var t2=hot.userData.t,rs=D.reasons.filter(function(q){return q.key===t2.r;})[0];head(t2.s+' · closed '+day(t2.t));
    tip.appendChild(row('', 'Result',(t2.p>0?'+':'')+money(t2.p)));tip.appendChild(row('', 'Closed by',rs?rs.label:t2.r));
    tip.appendChild(row('', 'Held',t2.h<48?t2.h+' h':(t2.h/24).toFixed(1)+' days'));showTip(e.clientX,e.clientY);}}
stage.addEventListener('pointerdown',function(e){if(e.target.closest&&e.target.closest('button'))return;dragging=true;moved=0;px=e.clientX;py=e.clientY;stage.classList.add('drag');});
window.addEventListener('pointerup',function(){dragging=false;stage.classList.remove('drag');});
stage.addEventListener('pointerleave',clearHot);
stage.addEventListener('pointermove',function(e){
  if(dragging){var dx=e.clientX-px,dy=e.clientY-py;px=e.clientX;py=e.clientY;moved+=Math.abs(dx)+Math.abs(dy);
    if(moved>4){touched=true;setSpin(false);HOME.az=O.az-=dx*.006;if(e.pointerType==='mouse')O.pol=Math.max(.45,Math.min(1.5,O.pol-dy*.005));clearHot();}
  }else hover(e);});
function setSpin(on){spin=on;var b=document.getElementById('spin');b.textContent=on?'Pause':'Play';b.setAttribute('aria-pressed',String(on));}
document.getElementById('spin').addEventListener('click',function(){sway=0;setSpin(!spin);});
document.getElementById('zoom-in').addEventListener('click',function(){touched=true;O.rad=Math.max(12,O.rad*.86);});
document.getElementById('zoom-out').addEventListener('click',function(){touched=true;O.rad=Math.min(70,O.rad*1.16);});
document.getElementById('reset').addEventListener('click',function(){touched=false;HOME.az=-.62;sway=0;O.az=HOME.az;O.pol=HOME.pol;size();});
var HINT={race:'Each ribbon is one way of holding $10,000. Height is what it is worth. Drag to turn, hover for exact values.',
  trades:'Each bar is one closed trade, standing in the lane of what closed it. Up is profit, down is loss. Hover a bar for the trade.'};
function show(v){cur=v;gA.visible=v==='race';gB.visible=v==='trades';clearHot();
  document.getElementById('tab-race').setAttribute('aria-selected',String(v==='race'));
  document.getElementById('tab-trades').setAttribute('aria-selected',String(v==='trades'));
  document.getElementById('hint').textContent=HINT[v];
  if(v==='trades'&&!still)bprog=0;if(v==='race'&&!still){prog=0;t0=performance.now();}}
document.getElementById('tab-race').addEventListener('click',function(){show('race');});
document.getElementById('tab-trades').addEventListener('click',function(){show('trades');});
if(window.ResizeObserver)new ResizeObserver(size).observe(stage);else window.addEventListener('resize',size);
size();setGrow(prog);if(still)setSpin(false);requestAnimationFrame(frame);
})();
</script>
"""


def main() -> Path:
    p = build()
    print(f"wrote {p}")
    return p
