"""Live 3D market page: majors and memecoins, drawn from free public feeds in the viewer's own browser.

`predix live3d` writes data/site/live.html. The page reads prices itself:

  majors     Binance public market data (data-api.binance.vision), 1-minute candles and the top 20 book levels
  memecoins  GeckoTerminal: trending Solana pools, 1-minute candles, and the token's authority and holder facts

It is display only. Nothing here signs, trades or touches a wallet, and no key is used: every endpoint is public.

Some viewers block network access from the page (a Claude artifact does). So a snapshot of the same feeds is baked
in at build time, and the page replays it, labelled as a replay, whenever a feed cannot be reached.
"""
from __future__ import annotations

import json
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

OUT = Path("data/site/live.html")
BINANCE = "https://data-api.binance.vision/api/v3"
GECKO = "https://api.geckoterminal.com/api/v2/networks/solana"
MAJORS = [("BTCUSDT", "BTC"), ("ETHUSDT", "ETH"), ("SOLUSDT", "SOL")]


def _get(url: str, tries: int = 4):
    """GET JSON. GeckoTerminal's free tier answers 429 readily, so back off and retry."""
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"accept": "application/json", "user-agent": "predix-dash/1.0"})
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.load(r)
        except Exception:  # noqa: BLE001 - a missing feed just leaves a hole in the snapshot
            if i == tries - 1:
                return None
            time.sleep(8 * (i + 1))
    return None


def _f(x, nd: int | None = None):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return round(v, nd) if nd is not None else float(f"{v:.6g}")


def pool_row(p: dict, tokens: dict) -> dict:
    """One GeckoTerminal pool, reduced to what the page draws. Mirrored by `poolRow` in the page script."""
    a = p["attributes"]
    tid = p["relationships"]["base_token"]["data"]["id"]
    tok = tokens.get(tid, {})
    chg = a.get("price_change_percentage") or {}
    tx = (a.get("transactions") or {}).get("h1") or {}
    return dict(
        pool=a["address"], addr=tid.split("_", 1)[-1],
        sym=str(tok.get("symbol") or a.get("name", "?").split(" / ")[0])[:12], name=str(tok.get("name") or "")[:40],
        price=_f(a.get("base_token_price_usd")), m5=_f(chg.get("m5"), 2), h1=_f(chg.get("h1"), 2),
        h24=_f(chg.get("h24"), 2), vol=_f((a.get("volume_usd") or {}).get("h24"), 0),
        liq=_f(a.get("reserve_in_usd"), 0), fdv=_f(a.get("fdv_usd"), 0), created=a.get("pool_created_at"),
        buys=tx.get("buys"), sells=tx.get("sells"),
        dex=((p["relationships"].get("dex") or {}).get("data") or {}).get("id") or "dex",
        tx5=sum(int(((a.get("transactions") or {}).get("m5") or {}).get(k) or 0) for k in ("buys", "sells")),
    )


def info_row(d: dict | None) -> dict | None:
    if not d or "data" not in d:
        return None
    a = d["data"]["attributes"]
    h = a.get("holders") or {}
    return dict(mint=a.get("mint_authority"), freeze=a.get("freeze_authority"), honeypot=a.get("is_honeypot"),
                top10=_f((h.get("distribution_percentage") or {}).get("top_10"), 1), holders=h.get("count"),
                score=_f(a.get("gt_score"), 0), dev=_f(a.get("developer_holding_percentage"), 1))


def trade_rows(d: dict | None) -> list:
    """GeckoTerminal pool trades as [ms, price, usd, 1 if buy], oldest first. Mirrored by `gtTrades` in the page."""
    out = []
    for x in (d or {}).get("data", []):
        a = x["attributes"]
        buy = a.get("kind") == "buy"
        ts = datetime.fromisoformat(a["block_timestamp"].replace("Z", "+00:00"))
        out.append([int(ts.timestamp() * 1000), _f(a.get("price_to_in_usd" if buy else "price_from_in_usd")),
                    _f(a.get("volume_in_usd"), 2), 1 if buy else 0])
    return out[::-1][-200:]


def snapshot(depth_frames: int = 24, meme_detail: int = 6) -> dict:
    """What the page falls back to when it cannot reach the feeds. Holes are left as holes, never filled in."""
    majors = {}
    for sym, _ in MAJORS:
        k = _get(f"{BINANCE}/klines?symbol={sym}&interval=1m&limit=240", tries=2) or []
        tr = _get(f"{BINANCE}/aggTrades?symbol={sym}&limit=400", tries=2) or []
        tk = _get(f"{BINANCE}/ticker/24hr?symbol={sym}", tries=2) or {}
        majors[sym] = dict(k=[[r[0]] + [_f(x) for x in r[1:6]] for r in k], depth=[],
                           tr=[[x["T"], _f(x["p"]), _f(x["q"]), 0 if x["m"] else 1] for x in tr],
                           ch=_f(tk.get("priceChangePercent"), 2))
    for _ in range(depth_frames):
        for sym, _ in MAJORS:
            d = _get(f"{BINANCE}/depth?symbol={sym}&limit=20", tries=1)
            if d:
                majors[sym]["depth"].append(dict(b=[[_f(p), _f(q)] for p, q in d["bids"]],
                                                 a=[[_f(p), _f(q)] for p, q in d["asks"]]))
        time.sleep(0.5)

    memes = []
    tr = _get(f"{GECKO}/trending_pools?page=1&include=base_token")
    if tr:
        tokens = {t["id"]: t["attributes"] for t in tr.get("included", [])}
        seen = set()
        for p in tr["data"]:
            row = pool_row(p, tokens)
            if row["addr"] in seen or not row["price"]:
                continue
            seen.add(row["addr"])
            memes.append(row)
        memes = memes[:12]
        for m in memes[:meme_detail]:
            time.sleep(2.5)
            o = _get(f"{GECKO}/pools/{m['pool']}/ohlcv/minute?aggregate=1&limit=240")
            if o:
                rows = o["data"]["attributes"]["ohlcv_list"]
                m["k"] = [[int(r[0]) * 1000] + [_f(x) for x in r[1:6]] for r in reversed(rows)]
            time.sleep(2.5)
            m["info"] = info_row(_get(f"{GECKO}/tokens/{m['addr']}/info"))
            time.sleep(2.5)
            m["tr"] = trade_rows(_get(f"{GECKO}/pools/{m['pool']}/trades"))
    px = {x["symbol"]: _f(x["price"]) for x in (_get(f"{BINANCE}/ticker/price", tries=2) or []) if x["symbol"].endswith("USDT")}
    return dict(t=int(time.time() * 1000), majors=majors, memes=memes, px=px)


def verdict() -> dict:
    """The paper-trading result, shown beside the live market so the page cannot be mistaken for advice."""
    try:
        from .report3d import data
        d = data()
        s = {x["key"]: x for x in d["series"]}
        if "memecoin_rules" in s and "hold_btc" in s:
            days = round((d["ts"][-1] - d["ts"][0]) / 86_400_000) if d["ts"] else 0
            step = max(1, len(d["ts"]) // 140)
            eq = dict(t=d["ts"][::step], sys=s["memecoin_rules"]["v"][::step], btc=s["hold_btc"]["v"][::step])
            from .report3d import _q
            op = _q("""SELECT strategy, symbol, qty, entry_price, entry_time, size_usd FROM paper_positions
                       WHERE NOT closed ORDER BY strategy, size_usd DESC""")
            rc = _q("""SELECT symbol, exit_time, pnl_usd, exit_reason, qty * entry_price AS cost FROM paper_trades
                       WHERE module = 'memecoin' AND exit_time IS NOT NULL AND pnl_usd IS NOT NULL
                       ORDER BY exit_time DESC LIMIT 8""")
            cash = _q("SELECT strategy, cash, updated_at FROM paper_state")
            book = dict(
                open=[dict(st=r.strategy, sym=str(r.symbol), qty=float(r.qty), entry=float(r.entry_price),
                           t=int(r.entry_time.timestamp() * 1000), size=float(r.size_usd)) for r in op.itertuples()],
                recent=[dict(sym=str(r.symbol or "?")[:14], t=int(r.exit_time.timestamp() * 1000), pnl=float(r.pnl_usd),
                             why=str(r.exit_reason).replace("_", " "), cost=float(r.cost or 0)) for r in rc.itertuples()],
                cash={r.strategy: float(r.cash) for r in cash.itertuples()},
                as_of=int(cash.updated_at.max().timestamp() * 1000) if len(cash) else None)
            return dict(eq=eq, start=d["start"], book=book, sys=round(s["memecoin_rules"]["ret"] * 100, 1), btc=round(s["hold_btc"]["ret"] * 100, 1),
                        n=d["n"], win=round(d["wins"] / d["n"] * 100) if d["n"] else 0, days=days)
    except Exception:  # noqa: BLE001 - the page still works without a database
        pass
    return {}


def build(standalone: bool = True, out: Path | None = None, snap: dict | None = None,
          studies: dict | None = None) -> Path:
    snap = snap if snap is not None else snapshot()
    now = datetime.now(timezone.utc)
    payload = json.dumps(dict(snap=snap, verdict=verdict(), majors=MAJORS, studies=studies or {}), separators=(",", ":")).replace("</", "<\\/")
    body = PAGE.replace("__NOW__", now.strftime("%d %b %Y, %H:%M UTC")).replace("__DATA__", payload)
    head = ('<title>Predix Live</title>\n<meta name="claude:viewport-fit-sides" content="cover">\n'
            '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&'
            'family=IBM+Plex+Sans:wght@400;500;600&display=swap">\n')
    doc = (f'<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
           f'<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n{head}</head>'
           f'<body>{body}</body></html>') if standalone else head + body
    out = out or OUT
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc, encoding="utf-8")
    return out


def main() -> Path:
    p = build()
    print(f"wrote {p} ({p.stat().st_size / 1024:.0f} KB)")
    return p


PAGE = r"""<style>
:root{--bg:#030409;--panel:#080b13;--line:#172033;--ink:#d9e5f3;--muted:#8090a8;--dim:#4d5b72;
--up:#22e0c2;--dn:#ff4d8d;--amb:#ffb224;--acc:#6aa8ff;color-scheme:dark;
--mono:"IBM Plex Mono",ui-monospace,Menlo,Consolas,monospace;--sans:"IBM Plex Sans",system-ui,-apple-system,"Segoe UI",sans-serif}
body{background:var(--bg);color:var(--ink);font:13px/1.45 var(--mono);margin:0}
.wrap{max-width:1500px;margin:0 auto;padding-block:10px 30px;
padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px))}
.top{display:flex;flex-wrap:wrap;gap:8px 16px;align-items:center;border:1px solid var(--line);background:var(--panel);padding:8px 12px;border-radius:6px}
.top h1{font:600 14px/1 var(--mono);margin:0;letter-spacing:.14em}.top h1 em{font-style:normal;color:var(--up)}
.tk{display:flex;gap:4px 14px;flex-wrap:wrap;flex:1 1 300px;min-width:0}
.tk button{all:unset;cursor:pointer;white-space:nowrap}.tk button:focus-visible{outline:1px solid var(--acc)}
.tk b{font-weight:500;color:var(--muted);margin-right:6px}.tk i{font-style:normal;margin-left:6px;font-size:11.5px}
.st{display:flex;gap:10px;align-items:center;white-space:nowrap;color:var(--muted);font-size:11.5px;letter-spacing:.08em;text-transform:uppercase}
.dot{display:inline-block;width:7px;height:7px;border-radius:50%;background:var(--dim);margin-right:6px}
.live .dot{background:var(--up);box-shadow:0 0 9px var(--up);animation:bl 1.4s infinite}.replay .dot{background:var(--amb)}
@keyframes bl{50%{opacity:.3}}
.up{color:var(--up)}.dn{color:var(--dn)}.amb{color:var(--amb)}.mu{color:var(--muted)}
.g{display:grid;gap:8px;margin-top:8px;grid-template-columns:minmax(0,1fr)}
@media(min-width:1040px){.g{grid-template-columns:250px minmax(0,1fr) 270px;
grid-template-areas:"side stage book" "graph graph paper" "pos pos rec" "tape log mini" "study study study"}
.a-pos{grid-area:pos}.a-rec{grid-area:rec}
.g>.tape{grid-area:tape;grid-column:1/2}.a-side{grid-area:side}.a-stage{grid-area:stage}.a-book{grid-area:book}.a-graph{grid-area:graph}
.a-paper{grid-area:paper}.a-tape{grid-area:tape}.a-log{grid-area:log}.a-mini{grid-area:mini}.a-study{grid-area:study}}
.p{border:1px solid var(--line);background:var(--panel);border-radius:6px;min-width:0;position:relative;overflow:hidden}
.p>h2{font:500 10.5px/1 var(--mono);letter-spacing:.16em;text-transform:uppercase;color:var(--muted);margin:0;padding:8px 10px;
border-bottom:1px solid var(--line);display:flex;justify-content:space-between;gap:8px}
.p>h2 span{color:var(--dim);letter-spacing:.06em;text-transform:none}
.bd{padding:10px}
.big{font:500 26px/1.15 var(--mono);text-shadow:0 0 16px rgba(34,224,194,.35)}
.kv{display:grid;grid-template-columns:1fr auto;gap:3px 10px;margin-top:8px;font-size:12px}.kv span:nth-child(odd){color:var(--muted)}
.kv span:nth-child(even){text-align:right}
.stage{height:440px;touch-action:none}.graph{height:400px;touch-action:none}
@media(max-width:640px){.stage{height:380px}.graph{height:340px}}
canvas.gl{display:block;width:100%;height:100%}
.scan::after{content:"";position:absolute;inset:0;pointer-events:none;
background:repeating-linear-gradient(0deg,rgba(255,255,255,.025) 0 1px,transparent 1px 3px),radial-gradient(ellipse at center,transparent 55%,rgba(0,0,0,.55) 100%)}
.hud{position:absolute;left:10px;top:34px;pointer-events:none;z-index:2;font-size:11.5px;color:var(--muted)}
.cap{position:absolute;left:10px;right:10px;bottom:6px;font:400 11.5px/1.4 var(--sans);color:var(--muted);pointer-events:none;z-index:2}
.lbl{position:absolute;font:500 10.5px/1 var(--mono);color:var(--muted);pointer-events:none;white-space:nowrap;z-index:1;transform:translate(-50%,-50%)}
.lbl.tag{color:var(--ink);background:rgba(8,11,19,.9);border:1px solid var(--up);padding:3px 5px;border-radius:3px;transform:translate(0,-50%)}
.lbl.n{color:var(--ink)}.lbl.hub{color:var(--amb);letter-spacing:.1em}
.tip{position:absolute;z-index:3;pointer-events:none;background:rgba(6,9,16,.95);border:1px solid var(--line);border-radius:5px;padding:7px 9px;font-size:11.5px;white-space:nowrap}
.tip span{color:var(--muted)}
.bk{font-size:11.5px}.bk div{display:grid;grid-template-columns:1fr 1fr;padding:1px 10px;position:relative}
.bk div span:last-child{text-align:right;color:var(--muted)}.bk div i{position:absolute;right:0;top:0;bottom:0;opacity:.16}
.bk .a i{background:var(--dn)}.bk .b i{background:var(--up)}.bk .mid{padding:5px 10px;color:var(--ink);border-block:1px solid var(--line);margin:3px 0}
.feed{height:250px;overflow:hidden;font-size:11.5px;padding:6px 10px}
.feed div{display:grid;gap:8px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#tape div{grid-template-columns:62px 38px 1fr auto}#log div{grid-template-columns:62px 1fr;white-space:normal}
#tape div:first-child,#log div:first-child{animation:fl .5s}@keyframes fl{from{background:rgba(106,168,255,.22)}}
.mini{display:block;width:100%;height:92px}.cv2{display:block;width:100%;height:120px}
.leg{display:flex;gap:12px;flex-wrap:wrap;font-size:11.5px;color:var(--muted);margin-top:6px}.leg i{display:inline-block;width:9px;height:9px;border-radius:2px;margin-right:5px}
.risk{list-style:none;margin:8px 0 0;padding:0;font-size:11.5px}.risk li{display:flex;justify-content:space-between;gap:8px;padding:3px 0;border-bottom:1px solid var(--line)}
.risk span:first-child{color:var(--muted)}.t-ok{color:var(--up)}.t-fail{color:var(--dn)}.t-na{color:var(--muted)}
.verd{margin-top:8px;padding:7px 9px;border:1px solid var(--line);border-radius:4px;font:400 12px/1.4 var(--sans)}.verd.fail{border-color:var(--dn)}
.sans{font:400 12.5px/1.5 var(--sans);color:var(--muted)}.sans b{color:var(--ink);font-weight:600}
.studies{display:grid;gap:10px;grid-template-columns:repeat(auto-fit,minmax(260px,1fr))}
.studies h3{font:500 12px/1.3 var(--mono);margin:0 0 4px;color:var(--ink)}
table{border-collapse:collapse;font-size:11.5px;width:100%}td,th{padding:2px 8px 2px 0;text-align:right;border-bottom:1px solid var(--line)}th{color:var(--muted);font-weight:500}td:first-child,th:first-child{text-align:left}
details{margin-top:10px}summary{cursor:pointer;color:var(--muted);font-size:11.5px}
@media(prefers-reduced-motion:reduce){.live .dot,#tape div:first-child,#log div:first-child{animation:none}}
</style>
<div class="wrap">
<div class="top"><h1>PREDIX<em>//</em>LIVE</h1><div class="tk" id="tk"></div>
<div class="st" id="status"><span><span class="dot"></span><span id="st-t">connecting</span></span><span>paper only</span><span id="clock"></span></div></div>

<div class="g">
<section class="p a-side"><h2>Market <span id="s-kind"></span></h2><div class="bd"><div class="mu" id="s-name"></div><div class="big" id="s-price">&nbsp;</div>
<div id="s-chg"></div><div class="kv" id="s-kv"></div><div id="riskbox" hidden><ul class="risk" id="risk"></ul><div class="verd" id="verd"></div></div></div></section>

<section class="p a-stage scan"><h2>Price, 1-minute candles <span id="c-info"></span></h2><div class="stage" id="stage"><canvas class="gl" id="cv"></canvas>
<div class="hud" id="hud"></div><div class="cap" id="cap"></div><div class="tip" id="tip" hidden></div></div></section>

<section class="p a-book"><h2 id="b-title">Order book</h2><div class="bk" id="book"></div></section>

<section class="p a-graph scan"><h2>Market map <span>tap a node to load it</span></h2><div class="graph" id="graph"><canvas class="gl" id="cv2"></canvas>
<div class="cap">Each memecoin sits on the exchange it trades on; exchanges hang off SOL. Higher means up over the last hour, lower means down. Dots moving along a line are scaled to trades in the last 5 minutes.</div>
<div class="tip" id="tip2" hidden></div></div></section>

<section class="p a-paper"><h2>Paper book <span id="p-span"></span></h2><div class="bd"><canvas class="cv2" id="eq"></canvas>
<div class="leg"><span><i style="background:var(--up)"></i>Predix system</span><span><i style="background:var(--amb)"></i>Hold BTC</span></div>
<div class="kv" id="p-kv"></div><p class="sans" id="p-verd" style="margin:8px 0 0"></p></div></section>

<section class="p a-pos"><h2>Open positions <span id="o-info"></span></h2><div class="bd"><div id="o-sys" class="sans"></div><div style="overflow-x:auto"><table id="o-tbl"></table></div></div></section>
<section class="p a-rec"><h2>Last closed trades <span>Predix memecoin system</span></h2><div class="bd"><div style="overflow-x:auto"><table id="r-tbl"></table></div></div></section>

<section class="p a-tape"><h2>Trade tape <span id="t-info"></span></h2><div class="feed" id="tape"></div></section>
<section class="p a-log"><h2>Event log <span>what the feeds just did</span></h2><div class="feed" id="log"></div></section>
<section class="p a-mini"><h2>Flow</h2><div class="bd"><div class="mu">Volume per minute</div><canvas class="mini" id="m-vol"></canvas>
<div class="mu" style="margin-top:6px">Buying minus selling, 10-second buckets</div><canvas class="mini" id="m-flow"></canvas></div></section>

<section class="p a-study"><h2>Methods under test <span>reproduced from public write-ups, scored before use</span></h2><div class="bd"><div class="studies" id="studies"></div></div></section>
</div>
<details><summary>The last 15 candles as a table</summary><div style="overflow-x:auto" id="tbl"></div></details>
<p class="sans" style="margin-top:10px">Majors: Binance public market data. Memecoins: GeckoTerminal trending Solana pools. This page shows the market and scores methods on paper.
It holds no keys, connects to no wallet and cannot place a trade. Snapshot baked __NOW__. Drag to turn, scroll or pinch to zoom.</p>
</div>
<script type="application/json" id="px-data">__DATA__</script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
(function(){
var D=JSON.parse(document.getElementById('px-data').textContent),SNAP=D.snap,$=function(i){return document.getElementById(i)};
var BIN='https://data-api.binance.vision/api/v3',WS='wss://data-stream.binance.vision/ws/',GT='https://api.geckoterminal.com/api/v2/networks/solana';
var UP=0x22e0c2,DN=0xff4d8d,AMB=0xffb224,ACC=0x6aa8ff,N=90,F=24,SL=N+F,W=132,H=46;
var S={kind:'major',sym:D.majors[0][0],meme:null,live:{bin:null,gt:null},k:[],book:null,tape:[],memes:(SNAP.memes||[]).slice(),info:{},
       tick:{},flow:{},cone:null,note:''};
var selT=[],ws=null,gen=0,reduce=matchMedia('(prefers-reduced-motion:reduce)').matches;
D.majors.forEach(function(m){var s=(SNAP.majors||{})[m[0]];if(s&&s.k.length)S.tick[m[0]]={p:s.k[s.k.length-1][4],ch:s.ch};});

/* ---------- formatting ---------- */
function fp(v){if(v==null||!isFinite(v))return '–';var a=Math.abs(v);
  if(a>=1000)return '$'+v.toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2});
  if(a>=1)return '$'+v.toFixed(a>=100?2:3);if(a>=0.01)return '$'+v.toFixed(4);if(a===0)return '$0';
  var e=Math.floor(Math.log10(a));return '$'+v.toFixed(Math.min(12,2-e));}
function fm(v){if(v==null||!isFinite(v))return '–';var a=Math.abs(v);
  return '$'+(a>=1e9?(v/1e9).toFixed(2)+'B':a>=1e6?(v/1e6).toFixed(2)+'M':a>=1e3?(v/1e3).toFixed(1)+'K':v.toFixed(a>=10?0:2));}
function fq(v){var a=Math.abs(v);return a>=1e6?(v/1e6).toFixed(2)+'M':a>=1e3?(v/1e3).toFixed(1)+'K':v.toFixed(a>=10?1:a>=.1?3:5);}
function pc(v,d){return v==null||!isFinite(v)?'–':(v>=0?'+':'−')+Math.abs(v).toFixed(d==null?2:d)+'%';}
function cl(v){return v>=0?'up':'dn';}
function two(n){return ('0'+n).slice(-2);}
function hms(t){var d=new Date(t);return two(d.getHours())+':'+two(d.getMinutes())+':'+two(d.getSeconds());}
function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]});}
function ageH(iso){return iso?(Date.now()-Date.parse(iso))/36e5:null;}
function snapWhen(){return new Date(SNAP.t).toUTCString().slice(5,22)+' UTC';}

/* ---------- network ---------- */
function getJSON(url,ms){var c=new AbortController(),t=setTimeout(function(){c.abort()},ms||6000);
  return fetch(url,{signal:c.signal,headers:{accept:'application/json'}}).then(function(r){clearTimeout(t);if(!r.ok)throw new Error('http '+r.status);return r.json()});}
function every(ms,fn){selT.push(setInterval(fn,ms));}
function stopSel(){selT.forEach(clearInterval);selT=[];if(ws){try{ws.onclose=null;ws.close()}catch(e){}ws=null}gen++;}
function poolRow(p,tokens){var a=p.attributes,rel=p.relationships,tid=rel.base_token.data.id,tok=tokens[tid]||{},c=a.price_change_percentage||{},
  tx=a.transactions||{},h=tx.h1||{},m=tx.m5||{},v=a.volume_usd||{};
  return {pool:a.address,addr:tid.split('_').slice(1).join('_'),sym:String(tok.symbol||(a.name||'?').split(' / ')[0]).slice(0,12),name:String(tok.name||'').slice(0,40),
    price:+a.base_token_price_usd,m5:+c.m5,h1:+c.h1,h24:+c.h24,vol:+v.h24,liq:+a.reserve_in_usd,fdv:+a.fdv_usd,created:a.pool_created_at,buys:h.buys,sells:h.sells,
    dex:(rel.dex&&rel.dex.data&&rel.dex.data.id)||'dex',tx5:(+m.buys||0)+(+m.sells||0)};}
function infoRow(d){var a=d.data.attributes,h=a.holders||{},dp=h.distribution_percentage||{};
  return {mint:a.mint_authority,freeze:a.freeze_authority,honeypot:a.is_honeypot,top10:dp.top_10!=null?+dp.top_10:null,holders:h.count};}
function gtTrades(d){return (d.data||[]).map(function(x){var a=x.attributes,buy=a.kind==='buy';
  return [Date.parse(a.block_timestamp),+(buy?a.price_to_in_usd:a.price_from_in_usd),+a.volume_in_usd,buy?1:0]}).reverse();}

/* ---------- log + tape ---------- */
function log(msg,c){var el=$('log'),d=document.createElement('div');d.innerHTML='<span class="mu">'+hms(Date.now())+'</span><span'+(c?' class="'+c+'"':'')+'>'+msg+'</span>';
  el.insertBefore(d,el.firstChild);while(el.children.length>40)el.removeChild(el.lastChild);}
var tapeQ=[],avgN=0,avgS=0;
function pushTrade(t,p,usd,buy){S.tape.push([t,p,usd,buy]);if(S.tape.length>400)S.tape.shift();tapeQ.push([t,p,usd,buy]);if(tapeQ.length>60)tapeQ.splice(0,tapeQ.length-60);
  var b=Math.floor(t/10000),f=S.flow[b]||(S.flow[b]={b:0,s:0});if(buy)f.b+=usd;else f.s+=usd;
  avgN=Math.min(avgN+1,300);avgS+=(usd-avgS)/avgN;
  if(avgN>40&&usd>avgS*12&&usd>500)log('large '+(buy?'buy':'sell')+' '+fm(usd)+' at '+fp(p),buy?'up':'dn');}
function drainTape(){if(!tapeQ.length)return;var el=$('tape'),take=tapeQ.splice(0,Math.max(1,Math.ceil(tapeQ.length/6)));
  take.forEach(function(x){var d=document.createElement('div');
    d.innerHTML='<span class="mu">'+hms(x[0])+'</span><span class="'+(x[3]?'up':'dn')+'">'+(x[3]?'BUY':'SELL')+'</span><span>'+fp(x[1])+'</span><span class="mu">'+fm(x[2])+'</span>';
    el.insertBefore(d,el.firstChild);});while(el.children.length>16)el.removeChild(el.lastChild);}
setInterval(drainTape,160);

/* ---------- 3D stage: candles, range cone, beam ---------- */
function glowTex(){var c=document.createElement('canvas');c.width=c.height=64;var x=c.getContext('2d'),g=x.createRadialGradient(32,32,0,32,32,32);
  g.addColorStop(0,'rgba(255,255,255,1)');g.addColorStop(.25,'rgba(255,255,255,.55)');g.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=g;x.fillRect(0,0,64,64);return new THREE.CanvasTexture(c);}
var GLOW=glowTex();
function sprite(color,size){var s=new THREE.Sprite(new THREE.SpriteMaterial({map:GLOW,color:color,transparent:true,blending:THREE.AdditiveBlending,depthWrite:false}));s.scale.set(size,size,1);return s;}
function mkR(cv){var R=new THREE.WebGLRenderer({canvas:cv,antialias:true});R.setPixelRatio(Math.min(devicePixelRatio||1,2));R.setClearColor(0x030409,1);return R;}
var stage=$('stage'),cv=$('cv'),R=mkR(cv),scene=new THREE.Scene();scene.fog=new THREE.Fog(0x030409,160,340);
var cam=new THREE.PerspectiveCamera(36,2,1,900);
scene.add(new THREE.AmbientLight(0xffffff,.6));var dl=new THREE.DirectionalLight(0xffffff,.6);dl.position.set(30,90,90);scene.add(dl);
var fl=new THREE.GridHelper(280,56,0x12384a,0x0c1c2c);scene.add(fl);
var wl=new THREE.GridHelper(280,56,0x103043,0x0a1724);wl.rotation.x=Math.PI/2;wl.position.z=-22;scene.add(wl);
var box=new THREE.BoxGeometry(1,1,1);
function mat(c,e,o){var m=new THREE.MeshLambertMaterial({color:c,emissive:c,emissiveIntensity:e});if(o){m.transparent=true;m.opacity=o;}return m;}
var mUp=mat(UP,.6),mDn=mat(DN,.6),mUpV=mat(UP,.25,.5),mDnV=mat(DN,.25,.5);
var bodies=[],wicks=[],vols=[];
for(var i=0;i<N;i++){var b=new THREE.Mesh(box,mUp),w=new THREE.Mesh(box,mUp),v=new THREE.Mesh(box,mUpV);b.userData.i=w.userData.i=v.userData.i=i;bodies.push(b);wicks.push(w);vols.push(v);scene.add(b,w,v);}
var lastLine=new THREE.Mesh(box,new THREE.MeshBasicMaterial({color:UP,transparent:true,opacity:.45}));scene.add(lastLine);
var beam=new THREE.Mesh(box,new THREE.MeshBasicMaterial({color:UP,transparent:true,opacity:.5,blending:THREE.AdditiveBlending,depthWrite:false}));scene.add(beam);
var beamHalo=new THREE.Mesh(box,new THREE.MeshBasicMaterial({color:UP,transparent:true,opacity:.1,blending:THREE.AdditiveBlending,depthWrite:false}));scene.add(beamHalo);
var orb=sprite(UP,16),orb2=sprite(0xffffff,6);scene.add(orb,orb2);
var ring=new THREE.Mesh(new THREE.RingGeometry(3.2,3.6,48),new THREE.MeshBasicMaterial({color:UP,transparent:true,opacity:.7,side:THREE.DoubleSide,blending:THREE.AdditiveBlending,depthWrite:false}));scene.add(ring);
var coneG=new THREE.BufferGeometry();coneG.setAttribute('position',new THREE.BufferAttribute(new Float32Array((F+1)*2*3),3));
(function(){var ix=[];for(var i=0;i<F;i++){var a=i*2;ix.push(a,a+1,a+2,a+1,a+3,a+2);}coneG.setIndex(ix);})();
var cone=new THREE.Mesh(coneG,new THREE.MeshBasicMaterial({color:UP,transparent:true,opacity:.13,side:THREE.DoubleSide,blending:THREE.AdditiveBlending,depthWrite:false}));scene.add(cone);
var edgeG=new THREE.BufferGeometry();edgeG.setAttribute('position',new THREE.BufferAttribute(new Float32Array((F+1)*2*3),3));
var coneEdge=new THREE.LineSegments(edgeG,new THREE.LineBasicMaterial({color:UP,transparent:true,opacity:.55}));scene.add(coneEdge);
function mkLabel(host,c){var e=document.createElement('div');e.className='lbl'+(c?' '+c:'');e.hidden=true;host.appendChild(e);return e;}
var lHi=mkLabel(stage),lLo=mkLabel(stage),lLast=mkLabel(stage,'tag'),lC1=mkLabel(stage),lC2=mkLabel(stage);
var orbit={az:-.3,el:.2,dist:150,idle:9,drag:false};
function fit(Rr,c,host){var w=host.clientWidth,h=host.clientHeight;Rr.setSize(w,h,false);c.aspect=w/h;c.updateProjectionMatrix();}
function place(host,c,el,x,y,z,txt){var v=new THREE.Vector3(x,y,z).project(c);if(v.z>1){el.hidden=true;return null;}
  var px=(v.x+1)/2*host.clientWidth,py=(1-v.y)/2*host.clientHeight;el.style.left=px+'px';el.style.top=py+'px';if(txt!=null)el.textContent=txt;el.hidden=false;return [px,py];}
var view={lo:0,hi:1,shown:[],n:0,step:W/SL};
function yOf(p){return 3+(p-view.lo)/(view.hi-view.lo||1)*H;}
function xOf(i){return (i-(SL-1)/2)*view.step;}
function coneStats(k){var c=k.map(function(x){return Math.log(x[4])}),r=[],i;for(i=1;i<c.length;i++)r.push(c[i]-c[i-1]);
  function sd(a,b){var s=0,n=b-a;for(var j=a;j<b;j++)s+=r[j]*r[j];return Math.sqrt(s/n);}
  if(r.length<40)return null;var L=Math.min(60,r.length),sig=sd(r.length-L,r.length),hit=0,n=0;
  for(i=L;i+F<c.length;i+=3){var s=sd(i-L,i);if(!s)continue;n++;if(Math.abs(c[i+F]-c[i])<=1.2816*s*Math.sqrt(F))hit++;}
  return {sig:sig,hit:hit,n:n};}
function drawCandles(){var k=S.k.slice(-N),n=k.length,lo=Infinity,hi=-Infinity,mv=0,i;view.shown=k;view.n=n;
  k.forEach(function(c){lo=Math.min(lo,c[3]);hi=Math.max(hi,c[2]);mv=Math.max(mv,c[5])});
  var cs=S.cone=n?coneStats(S.k):null,last=n?k[n-1][4]:0;
  if(cs){var bm=Math.exp(1.2816*cs.sig*Math.sqrt(F));lo=Math.min(lo,last/bm);hi=Math.max(hi,last*bm);}
  if(!(hi>lo)){hi=lo*1.001+1e-12;}view.lo=lo;view.hi=hi;var st=view.step;
  for(i=0;i<N;i++){var c=k[i],b=bodies[i],w=wicks[i],v=vols[i];b.visible=w.visible=v.visible=!!c;if(!c)continue;
    var x=xOf(i+N-n),up=c[4]>=c[1],yo=yOf(c[1]),yc=yOf(c[4]);b.material=w.material=up?mUp:mDn;v.material=up?mUpV:mDnV;
    b.position.set(x,(yo+yc)/2,0);b.scale.set(st*.66,Math.max(Math.abs(yc-yo),.2),st*.66);
    var yh=yOf(c[2]),yl=yOf(c[3]);w.position.set(x,(yh+yl)/2,0);w.scale.set(st*.12,Math.max(yh-yl,.2),st*.12);
    var vh=mv?Math.max(c[5]/mv*10,.08):.08;v.position.set(x,vh/2,15);v.scale.set(st*.66,vh,2.6);}
  var on=n>0;[lastLine,beam,beamHalo,orb,orb2,ring].forEach(function(o){o.visible=on});cone.visible=coneEdge.visible=on&&!!cs;if(!on)return;
  var lx=xOf(N-1),ly=yOf(last);view.lx=lx;view.ly=ly;
  lastLine.position.set(0,ly,0);lastLine.scale.set(W+10,.1,.1);beam.position.set(lx,H/2+6,0);beam.scale.set(.25,H+26,.25);
  beamHalo.position.copy(beam.position);beamHalo.scale.set(2.4,H+26,.1);orb.position.set(lx,ly,.5);orb2.position.set(lx,ly,.6);ring.position.set(lx,ly,.4);
  if(cs){var P=coneG.attributes.position,E=edgeG.attributes.position;
    for(i=0;i<=F;i++){var bd=Math.exp(1.2816*cs.sig*Math.sqrt(i)),x2=lx+i*st,y1=yOf(last*bd),y0=yOf(last/bd);P.setXYZ(i*2,x2,y1,0);P.setXYZ(i*2+1,x2,y0,0);}
    for(i=0;i<F;i++){var a=i*4;E.setXYZ(a,P.getX(i*2),P.getY(i*2),0);E.setXYZ(a+1,P.getX(i*2+2),P.getY(i*2+2),0);
      E.setXYZ(a+2,P.getX(i*2+1),P.getY(i*2+1),0);E.setXYZ(a+3,P.getX(i*2+3),P.getY(i*2+3),0);}
    P.needsUpdate=E.needsUpdate=true;coneG.computeBoundingSphere();edgeG.computeBoundingSphere();view.c1=last*bm;view.c0=last/bm;}}
edgeG.setAttribute('position',new THREE.BufferAttribute(new Float32Array(F*4*3),3));
function overlay(){[lHi,lLo,lLast,lC1,lC2].forEach(function(l){l.hidden=true});if(!view.n)return;
  place(stage,cam,lHi,xOf(N-view.n)-5,yOf(view.hi),0,fp(view.hi));place(stage,cam,lLo,xOf(N-view.n)-5,yOf(view.lo),0,fp(view.lo));
  var k=view.shown,p=place(stage,cam,lLast,view.lx+3,view.ly,0,fp(k[k.length-1][4]));
  if(S.cone){var ex=xOf(SL-1)+2;place(stage,cam,lC1,ex,yOf(view.c1),0,fp(view.c1));place(stage,cam,lC2,ex,yOf(view.c0),0,fp(view.c0));
    [lC1,lC2].forEach(function(l){var m=stage.clientWidth-l.offsetWidth/2-4;if(parseFloat(l.style.left)>m)l.style.left=m+'px';});}}

/* ---------- 3D market map ---------- */
var gHost=$('graph'),cv2=$('cv2'),R2=mkR(cv2),sc2=new THREE.Scene();sc2.fog=new THREE.Fog(0x030409,120,300);
var cam2=new THREE.PerspectiveCamera(40,2,1,800),world=new THREE.Group();sc2.add(world);
var o2={az:0,el:.42,dist:108,drag:false,idle:9},nodes=[],links=[],linkMesh=null,pts=null,ptMeta=[],gLabels=[];
function buildGraph(){while(world.children.length)world.remove(world.children[0]);gLabels.forEach(function(l){l.remove()});gLabels=[];nodes=[];links=[];
  function add(n){n.sp=sprite(n.color,n.size);n.sp.position.set(n.x,n.y,n.z);n.sp.userData.n=n;world.add(n.sp);n.core=sprite(0xffffff,n.size*.3);n.core.position.copy(n.sp.position);world.add(n.core);
    n.lbl=mkLabel(gHost,n.hub?'hub':'n');gLabels.push(n.lbl);nodes.push(n);return n;}
  var sol=add({id:'SOL',label:'SOL',hub:true,x:0,y:0,z:0,color:AMB,size:15});
  var dex={},names=[];S.memes.forEach(function(m){if(!dex[m.dex]){dex[m.dex]=[];names.push(m.dex)}dex[m.dex].push(m)});
  var hubs=names.length+1,lv=S.memes.map(function(m){return Math.log10(Math.max(m.vol||1,1))}),lo=Math.min.apply(0,lv.concat([9])),hi=Math.max.apply(0,lv.concat([0]));
  names.forEach(function(nm,hi_){var a=hi_/hubs*Math.PI*2+.4,hx=Math.cos(a)*38,hz=Math.sin(a)*38,hub=add({id:'dex:'+nm,label:nm.toUpperCase().slice(0,14),hub:true,x:hx,y:0,z:hz,color:ACC,size:9});
    links.push({a:sol,b:hub,rate:1});
    dex[nm].forEach(function(m,j){var cnt=dex[nm].length,b=a+(j-(cnt-1)/2)*(Math.min(2.4,cnt*.5)/Math.max(cnt-1,1)),r=20+(j%2)*10;
      var n=add({id:m.addr,label:m.sym,meme:m,x:hx+Math.cos(b)*r,y:Math.max(-16,Math.min(16,(m.h1||0)*.8)),z:hz+Math.sin(b)*r,color:m.h1>=0?UP:DN,
        size:6+9*((Math.log10(Math.max(m.vol||1,1))-lo)/((hi-lo)||1))});links.push({a:hub,b:n,rate:Math.max(1,Math.min(7,Math.round((m.tx5||0)/12)))});});});
  var ba=(hubs-1)/hubs*Math.PI*2+.4,bx=Math.cos(ba)*38,bz=Math.sin(ba)*38,bin=add({id:'dex:binance',label:'BINANCE',hub:true,x:bx,y:0,z:bz,color:ACC,size:9});
  D.majors.forEach(function(m,j){var t=S.tick[m[0]]||{},b=ba+(j-1)*.55,n=add({id:m[0],label:m[1],major:m[0],x:bx+Math.cos(b)*24,y:Math.max(-16,Math.min(16,(t.ch||0)*2)),z:bz+Math.sin(b)*24,
      color:(t.ch||0)>=0?UP:DN,size:13});links.push({a:bin,b:n,rate:6});});
  var lp=[];links.forEach(function(l){lp.push(l.a.x,l.a.y,l.a.z,l.b.x,l.b.y,l.b.z)});var lg=new THREE.BufferGeometry();lg.setAttribute('position',new THREE.Float32BufferAttribute(lp,3));
  linkMesh=new THREE.LineSegments(lg,new THREE.LineBasicMaterial({color:0x2a5d8a,transparent:true,opacity:.55,blending:THREE.AdditiveBlending,depthWrite:false}));world.add(linkMesh);
  ptMeta=[];links.forEach(function(l){for(var i=0;i<l.rate;i++)ptMeta.push({l:l,ph:Math.random(),sp:.12+Math.random()*.1+l.rate*.03})});
  var pg=new THREE.BufferGeometry();pg.setAttribute('position',new THREE.BufferAttribute(new Float32Array(ptMeta.length*3),3));
  pts=new THREE.Points(pg,new THREE.PointsMaterial({map:GLOW,color:0xbfe9ff,size:3.2,transparent:true,blending:THREE.AdditiveBlending,depthWrite:false}));world.add(pts);markSel();}
function selId(){return S.kind==='major'?S.sym:(S.meme&&S.meme.addr);}
function markSel(){var id=selId();nodes.forEach(function(n){n.sel=n.id===id;n.core.scale.setScalar(n.size*(n.sel?.75:.3))});}
function graphFrame(t,dt){if(pts){var P=pts.geometry.attributes.position;ptMeta.forEach(function(m,i){m.ph=(m.ph+dt*m.sp*(reduce?.2:1))%1;var a=m.l.a,b=m.l.b,f=m.ph;
      P.setXYZ(i,a.x+(b.x-a.x)*f,a.y+(b.y-a.y)*f,a.z+(b.z-a.z)*f)});P.needsUpdate=true;}
  nodes.forEach(function(n,i){var s=n.size*(1+(reduce?0:.08*Math.sin(t/420+i)))*(n.sel?1.5:1);n.sp.scale.set(s,s,1);});
  o2.idle+=dt;if(!reduce&&!o2.drag&&o2.idle>2)world.rotation.y+=dt*.07;
  var ce=Math.cos(o2.el),d=o2.dist*(cam2.aspect<1.3?1.35:1);cam2.position.set(d*Math.sin(o2.az)*ce,d*Math.sin(o2.el),d*Math.cos(o2.az)*ce);cam2.lookAt(0,0,0);
  R2.render(sc2,cam2);var used=[],v=new THREE.Vector3();
  nodes.slice().sort(function(a,b){return (b.sel?1e3:b.size)-(a.sel?1e3:a.size)}).forEach(function(n){n.sp.getWorldPosition(v);var p=place(gHost,cam2,n.lbl,v.x,v.y+n.size*.45+2,v.z,n.label);if(!p)return;
    var w=n.lbl.offsetWidth+6,r=[p[0]-w/2,p[1]-8,p[0]+w/2,p[1]+8];if(used.some(function(u){return r[0]<u[2]&&r[2]>u[0]&&r[1]<u[3]&&r[3]>u[1]}))n.lbl.hidden=true;else used.push(r);});}

/* ---------- panels ---------- */
function status(){var live=S.kind==='major'?S.live.bin:S.live.gt,el=$('status');el.className='st '+(live?'live':live===false?'replay':'');$('st-t').textContent=live?'live':live===false?'snapshot replay':'connecting';}
function ticker(){$('tk').innerHTML=D.majors.map(function(m){var t=S.tick[m[0]]||{};return '<button data-s="'+m[0]+'"><b>'+m[1]+'</b>'+fp(t.p)+'<i class="'+cl(t.ch||0)+'">'+pc(t.ch)+'</i></button>'}).join('');}
function side(){var k=S.k,n=k.length,last=n?k[n-1][4]:null,first=n?k[Math.max(0,n-60)][1]:null,ch=last&&first?(last/first-1)*100:null,m=S.meme,kv='';
  $('s-kind').textContent=S.kind==='major'?'Binance spot':'Solana pool';$('s-name').textContent=S.kind==='major'?S.sym.replace('USDT',' / USDT'):(m?m.sym+' · '+m.name:'');
  $('s-price').textContent=fp(last);$('s-chg').innerHTML=ch==null?'':'<span class="'+cl(ch)+'">'+pc(ch)+'</span> <span class="mu">last hour</span>';
  function row(a,b){kv+='<span>'+a+'</span><span>'+b+'</span>';}
  if(n){var w=k.slice(-N),hi=-Infinity,lo=Infinity,vol=0;w.forEach(function(c){hi=Math.max(hi,c[2]);lo=Math.min(lo,c[3]);vol+=c[5]});
    row('High, '+w.length+'m',fp(hi));row('Low, '+w.length+'m',fp(lo));row('Volume',S.kind==='major'?fq(vol)+' '+S.sym.replace('USDT',''):fm(vol));}
  if(S.cone){row('Volatility, per min',(S.cone.sig*100).toFixed(3)+'%');row('Range held',S.cone.n?S.cone.hit+' of '+S.cone.n:'–');}
  if(S.kind==='major'&&S.book){var sp=S.book.a[0][0]-S.book.b[0][0];row('Spread',(sp/S.book.b[0][0]*1e4).toFixed(3)+' bp');}
  if(S.kind==='meme'&&m){row('Liquidity',fm(m.liq));row('24h volume',fm(m.vol));row('24h change','<span class="'+cl(m.h24)+'">'+pc(m.h24)+'</span>');}
  $('s-kv').innerHTML=kv;
  $('c-info').textContent=S.cone?'shaded: where 80% of moves of this size have landed, next '+F+' min':'';
  $('cap').textContent=S.note+(S.cone?'The shaded fan is a volatility range, not a call on direction. Over this window it held '+S.cone.hit+' of '+S.cone.n+' times; 80% is the target.':'');
  risk();status();}
function risk(){var box=$('riskbox');box.hidden=!(S.kind==='meme'&&S.meme);if(box.hidden)return;var m=S.meme,inf=S.info[m.addr],fails=0,h='';
  function row(n,v,st){if(st==='fail')fails++;h+='<li><span>'+n+'</span><span class="t-'+st+'">'+esc(v)+'</span></li>';}
  row('Liquidity',fm(m.liq),m.liq==null?'na':m.liq<25000?'fail':'ok');var a=ageH(m.created);row('Pool age',a==null?'–':a<48?a.toFixed(0)+'h':(a/24).toFixed(0)+'d',a==null?'na':a<24?'fail':'ok');
  if(inf){row('Creator can mint',inf.mint||'unknown',inf.mint==='no'?'ok':!inf.mint||inf.mint==='unknown'?'na':'fail');
    row('Creator can freeze',inf.freeze||'unknown',inf.freeze==='no'?'ok':!inf.freeze||inf.freeze==='unknown'?'na':'fail');
    row('Top 10 wallets',inf.top10==null?'unknown':inf.top10.toFixed(1)+'%',inf.top10==null?'na':inf.top10>40?'fail':'ok');
    row('Honeypot flag',inf.honeypot||'unknown',inf.honeypot==='yes'?'fail':inf.honeypot==='no'?'ok':'na');}
  else row('Mint, freeze, holders',inf===null?'not available':'loading','na');
  $('risk').innerHTML=h;var v=$('verd');if(fails){v.className='verd fail';v.innerHTML='<b>Avoid.</b> '+fails+' safety check'+(fails>1?'s':'')+' failed.';}
  else{v.className='verd';v.innerHTML='<b>No red flags in this quick screen.</b> That is not a reason to buy.';}
  if(m._logged!==fails&&inf!==undefined){m._logged=fails;log('risk screen '+esc(m.sym)+': '+(fails?fails+' failed, avoid':'no red flags'),fails?'dn':'mu');}}
function bookPanel(){var el=$('book');if(S.kind==='meme'){var m=S.meme||{},b=+m.buys||0,s=+m.sells||0,t=b+s||1;$('b-title').textContent='Pool, last hour';
    el.innerHTML='<div class="mid" style="display:block">A pool has no order book. Price moves with each swap.</div><div class="b"><i style="width:'+(b/t*100)+'%"></i><span class="up">buys</span><span>'+b+'</span></div>'+
      '<div class="a"><i style="width:'+(s/t*100)+'%"></i><span class="dn">sells</span><span>'+s+'</span></div><div><span class="mu">market value</span><span>'+fm(m.fdv)+'</span></div><div><span class="mu">exchange</span><span>'+esc(m.dex||'')+'</span></div>';return;}
  $('b-title').textContent='Order book';var bk=S.book;if(!bk){el.innerHTML='<div class="mid" style="display:block">'+(S.live.bin===false?'No book in the snapshot.':'Waiting for the book.')+'</div>';return;}
  var a=bk.a.slice(0,11),b=bk.b.slice(0,11),ca=0,cb=0,A=a.map(function(x){ca+=x[1];return [x[0],x[1],ca]}),B=b.map(function(x){cb+=x[1];return [x[0],x[1],cb]}),mx=Math.max(ca,cb)||1;
  el.innerHTML=A.reverse().map(function(x){return '<div class="a"><i style="width:'+(x[2]/mx*100)+'%"></i><span class="dn">'+fp(x[0])+'</span><span>'+fq(x[1])+'</span></div>'}).join('')+
    '<div class="mid"><span>'+fp((bk.a[0][0]+bk.b[0][0])/2)+'</span><span>'+(cb/(ca+cb)*100).toFixed(0)+'% bids</span></div>'+
    B.map(function(x){return '<div class="b"><i style="width:'+(x[2]/mx*100)+'%"></i><span class="up">'+fp(x[0])+'</span><span>'+fq(x[1])+'</span></div>'}).join('');}
function c2d(id){var c=$(id),r=c.getBoundingClientRect(),d=Math.min(devicePixelRatio||1,2);if(c.width!==Math.round(r.width*d)){c.width=Math.round(r.width*d);c.height=Math.round(r.height*d);}
  var x=c.getContext('2d');x.setTransform(d,0,0,d,0,0);x.clearRect(0,0,r.width,r.height);return {x:x,w:r.width,h:r.height};}
var CU='#22e0c2',CD='#ff4d8d';
function minis(){var k=S.k.slice(-60),g=c2d('m-vol'),mv=0;k.forEach(function(c){mv=Math.max(mv,c[5])});var bw=g.w/60;
  k.forEach(function(c,i){var h=mv?c[5]/mv*(g.h-4):0;g.x.fillStyle=c[4]>=c[1]?CU:CD;g.x.globalAlpha=.85;g.x.fillRect((i+60-k.length)*bw+1,g.h-h,Math.max(bw-2,1),h);});
  var f=c2d('m-flow'),now=Math.floor((S.tape.length?S.tape[S.tape.length-1][0]:Date.now())/10000),v=[],mx=0;
  for(var i=35;i>=0;i--){var b=S.flow[now-i],d=b?b.b-b.s:0;v.push(d);mx=Math.max(mx,Math.abs(d));}
  f.x.fillStyle='#172033';f.x.fillRect(0,f.h/2,f.w,1);var w=f.w/36;v.forEach(function(d,i){var h=mx?Math.abs(d)/mx*(f.h/2-3):0;f.x.fillStyle=d>=0?CU:CD;f.x.globalAlpha=.85;
    f.x.fillRect(i*w+1,d>=0?f.h/2-h:f.h/2+1,Math.max(w-2,1),h);});
  Object.keys(S.flow).forEach(function(b){if(+b<now-60)delete S.flow[b]});}
function paper(){var v=D.verdict||{},e=v.eq;if(!e){$('p-verd').textContent='No paper-trading result is attached to this build.';return;}
  var g=c2d('eq'),all=e.sys.concat(e.btc),lo=Math.min.apply(0,all),hi=Math.max.apply(0,all),n=e.sys.length;
  function line(a,col){g.x.beginPath();a.forEach(function(y,i){var X=4+i/(n-1)*(g.w-8),Y=6+(1-(y-lo)/(hi-lo))*(g.h-12);i?g.x.lineTo(X,Y):g.x.moveTo(X,Y)});g.x.strokeStyle=col;g.x.lineWidth=2;g.x.shadowColor=col;g.x.shadowBlur=8;g.x.stroke();}
  var y0=6+(1-(v.start-lo)/(hi-lo))*(g.h-12);g.x.fillStyle='#22304a';g.x.fillRect(0,y0,g.w,1);line(e.btc,'#ffb224');line(e.sys,CU);
  $('p-span').textContent=v.days+' days, $'+Math.round(v.start).toLocaleString('en-US')+' start';
  $('p-kv').innerHTML='<span>System</span><span class="'+cl(v.sys)+'">'+pc(v.sys,1)+'</span><span>Hold BTC</span><span class="'+cl(v.btc)+'">'+pc(v.btc,1)+'</span><span>Trades</span><span>'+v.n+'</span><span>Made money</span><span>'+v.win+'%</span>';
  $('p-verd').innerHTML=v.sys<v.btc?'<b>Verdict: no-go.</b> The memecoin system did worse than doing nothing.':'<b>The system beat holding Bitcoin</b> over this window.';}
var PX=Object.assign({},SNAP.px||{}),pxLive=false;
function positions(){var bk=(D.verdict||{}).book;if(!bk){$('o-sys').textContent='No paper book is attached to this build.';return;}
  var names={memecoin_rules:'Predix system',system_majors:'Predix majors',hold_btc:'Hold BTC',ew_top10:'Top-10 basket'},sys=bk.open.filter(function(o){return o.st==='memecoin_rules'||o.st==='system_majors'});
  $('o-info').textContent=(pxLive?'priced live':'priced at the '+snapWhen()+' snapshot')+' \u00b7 book updated '+new Date(bk.as_of).toUTCString().slice(5,22)+' UTC';
  $('o-sys').innerHTML=sys.length?'':'<b>Predix has no open trades right now.</b> The memecoin system is all in cash ('+fm(bk.cash.memecoin_rules)+' of its $10,000) and the majors trend rule is in cash until coins close above their 20-, 50- and 100-day averages. What is open below are the do-nothing benchmarks it is measured against.';
  var tot={},h='<thead><tr><th>Position</th><th>Book</th><th>Entry</th><th>Now</th><th>Value</th><th>Profit / loss</th></tr></thead><tbody>';
  bk.open.forEach(function(o){var p=PX[o.sym+'USDT'],val=p?o.qty*p:null,pl=val==null?null:val-o.size,t=tot[o.st]||(tot[o.st]={v:0,s:0,ok:true});if(val==null)t.ok=false;else t.v+=val;t.s+=o.size;
    h+='<tr><td>'+esc(o.sym)+'</td><td class="mu">'+(names[o.st]||o.st)+'</td><td>'+fp(o.entry)+'</td><td>'+fp(p)+'</td><td>'+(val==null?'\u2013':fm(val))+'</td><td class="'+(pl==null?'mu':cl(pl))+'">'+(pl==null?'no price':(pl>=0?'+':'\u2212')+fm(Math.abs(pl))+' ('+pc(pl/o.size*100,1)+')')+'</td></tr>';});
  Object.keys(tot).forEach(function(k){var t=tot[k];if(!t.ok||bk.open.filter(function(o){return o.st===k}).length<2)return;var pl=t.v-t.s;
    h+='<tr><td><b>'+(names[k]||k)+' total</b></td><td></td><td></td><td></td><td>'+fm(t.v)+'</td><td class="'+cl(pl)+'">'+(pl>=0?'+':'\u2212')+fm(Math.abs(pl))+' ('+pc(pl/t.s*100,1)+')</td></tr>';});
  $('o-tbl').innerHTML=h+'</tbody>';
  $('r-tbl').innerHTML='<thead><tr><th>Coin</th><th>Closed</th><th>Why</th><th>Profit / loss</th></tr></thead><tbody>'+bk.recent.map(function(r){var d=new Date(r.t);
    return '<tr><td>'+esc(r.sym)+'</td><td class="mu">'+d.toUTCString().slice(5,11)+' '+two(d.getUTCHours())+':'+two(d.getUTCMinutes())+'</td><td class="mu" style="text-align:left">'+esc(r.why)+'</td><td class="'+cl(r.pnl)+'">'+(r.pnl>=0?'+':'\u2212')+'$'+Math.abs(r.pnl).toFixed(2)+(r.cost?' ('+pc(r.pnl/r.cost*100,1)+')':'')+'</td></tr>'}).join('')+'</tbody>';}
function pxAll(){getJSON(BIN+'/ticker/price').then(function(r){r.forEach(function(x){PX[x.symbol]=+x.price});pxLive=true;positions();}).catch(function(){});}
function studies(){var s=D.studies||{},h='',k=s.kronos,p=s.polymarket;
  h+='<div><h3>Kronos candle forecaster</h3><p class="sans">The open-source model behind the “next 24 candles” dashboards. ';
  if(k&&k.major){var M=k.major,m=k.meme;h+='<b>Measured, and it failed.</b> On '+M.n+' forecasts for BTC, ETH and SOL, 24 hours ahead, its typical miss was '+(M.mae_kronos*100).toFixed(1)+'% against '+(M.mae_no_change*100).toFixed(1)+'% for assuming no change, and its 80% range held '+Math.round(M.cover_kronos*M.n)+' of '+M.n+' times. It called “up” every time in a falling market: it pulls its forecast back towards the recent average price.';
    if(m)h+=' On '+m.n+' memecoins judged 8 hours after first sight, it ranked future winners <b>worse than chance</b> ('+m.auc_up_kronos.toFixed(2)+', where 0.5 is a coin flip).';
    h+=' One falling fortnight is a narrow test, but nothing here earns it a place in the predictions.</p>';}
  else h+='<b>Not measured yet.</b> No forecast is shown until it has been scored against a no-change baseline.</p>';
  h+='</div><div><h3>Polymarket lag behind Binance</h3><p class="sans">The method in the viral “50 markets” bot posts: buy the 5-minute Bitcoin up/down market before it catches up with spot. ';
  if(p&&p.windows)h+='Over '+p.windows+' five-minute windows, a paper rule needing a '+(p.edge_min*100).toFixed(0)+'-cent edge took '+p.trades+' trades, won '+p.wins+', and ended '+(p.pnl_per_share>=0?'+':'−')+'$'+Math.abs(p.pnl_per_share).toFixed(2)+' per share staked. Fills assume no queue and no delay, which flatters it.</p>';
  else h+='<b>Collecting.</b> A read-only sampler is recording both feeds; nothing is reported until there are enough windows.</p>';
  var pm=s.memory;h+='</div><div><h3>Pattern memory</h3><p class="sans">Conditions that keep coming before a memecoin wins or loses, kept only if they repeat on separate days. ';
  if(pm)h+='Of '+pm.tested.toLocaleString('en-US')+' patterns tested, <b>'+pm.confirmed+' are remembered</b>, and '+pm.test.same_direction+' of '+pm.test.scored+' still pointed the same way on data held back to check them. Adding them to the model did not improve it measurably: it had already learned them.</p>';
  else h+='<b>Not mined in this build.</b></p>';
  h+='</div><div><h3>Predix memecoin rules</h3><p class="sans">Scam screen first, then a model score. Measured over '+((D.verdict||{}).days||'–')+' days of paper trading: see the paper book. <b>It lost to holding Bitcoin.</b></p></div>';
  $('studies').innerHTML=h;}
function table(){var k=S.k.slice(-15).reverse();$('tbl').innerHTML=k.length?'<table><thead><tr><th>Time</th><th>Open</th><th>High</th><th>Low</th><th>Close</th><th>Volume</th></tr></thead><tbody>'+
  k.map(function(c){return '<tr><td>'+hms(c[0]).slice(0,5)+'</td><td>'+fp(c[1])+'</td><td>'+fp(c[2])+'</td><td>'+fp(c[3])+'</td><td>'+fp(c[4])+'</td><td>'+fq(c[5])+'</td></tr>'}).join('')+'</tbody></table>':'';}
var dirty=true;function touch(){dirty=true;}
setInterval(function(){if(!dirty)return;dirty=false;drawCandles();side();bookPanel();minis();table();},250);

/* ---------- feeds ---------- */
function setK(rows){S.k=rows;touch();}
function onKline(c){var L=S.k[S.k.length-1];if(L&&L[0]===c[0])S.k[S.k.length-1]=c;else if(!L||c[0]>L[0]){S.k.push(c);if(S.k.length>260)S.k.shift();
    if(L)log('1m close '+fp(L[4])+' <span class="'+cl(L[4]-L[1])+'">'+pc((L[4]/L[1]-1)*100,3)+'</span>');}
  if(S.kind==='major'){var t=S.tick[S.sym]||(S.tick[S.sym]={});t.p=c[4];}touch();}
function replay(full,trades,frames){var g=gen,i=Math.max(1,full.length-45),j=0,q=0;setK(full.slice(0,i));S.tape=[];S.flow={};
  every(reduce?4000:1300,function(){if(g!==gen||!full.length)return;if(i>=full.length){i=Math.max(1,full.length-45);S.k=full.slice(0,i);}else onKline(full[i++]);touch();});
  if(trades&&trades.length)every(reduce?1200:240,function(){if(g!==gen)return;var x=trades[q++%trades.length];pushTrade(Date.now(),x[1],x[2],x[3]);touch();});
  if(frames&&frames.length)every(700,function(){if(g!==gen)return;S.book=frames[j++%frames.length];touch();});}
function startMajor(){var g=gen,sym=S.sym;S.k=[];S.book=null;S.note='';touch();
  getJSON(BIN+'/klines?symbol='+sym+'&interval=1m&limit=240').then(function(r){if(g!==gen)return;S.live.bin=true;log('connected: '+sym+' on Binance','up');
    setK(r.map(function(x){return [x[0],+x[1],+x[2],+x[3],+x[4],+x[5]]}));stream(sym,g);
  }).catch(function(){if(g!==gen)return;S.live.bin=false;var s=(SNAP.majors||{})[sym]||{k:[],depth:[],tr:[]};
    S.note='Replaying a snapshot from '+snapWhen()+'; this viewer blocks the live feed. ';log('live feed blocked here: replaying the '+snapWhen()+' snapshot','amb');
    replay(s.k,(s.tr||[]).map(function(x){return [x[0],x[1],x[1]*x[2],x[3]]}),s.depth);});}
var lastB=0;
function onDepth(d){var now=Date.now();if(now-lastB<300)return;lastB=now;S.book={b:d.bids.map(function(x){return [+x[0],+x[1]]}),a:d.asks.map(function(x){return [+x[0],+x[1]]})};touch();}
function stream(sym,g){var got=false,s=sym.toLowerCase(),lastId=0;
  function poll(){if(g!==gen||selT.length)return;log('stream closed: polling instead','amb');
    every(3000,function(){getJSON(BIN+'/klines?symbol='+sym+'&interval=1m&limit=2').then(function(r){if(g!==gen)return;r.forEach(function(x){onKline([x[0],+x[1],+x[2],+x[3],+x[4],+x[5]])})}).catch(function(){})});
    every(1500,function(){getJSON(BIN+'/depth?symbol='+sym+'&limit=20').then(function(d){if(g===gen)onDepth(d)}).catch(function(){})});
    every(2000,function(){getJSON(BIN+'/aggTrades?symbol='+sym+'&limit=40').then(function(r){if(g!==gen)return;r.forEach(function(x){if(x.a>lastId){lastId=x.a;pushTrade(x.T,+x.p,+x.p*+x.q,x.m?0:1)}});touch()}).catch(function(){})});}
  try{ws=new WebSocket(WS+s+'@kline_1m/'+s+'@depth20@100ms/'+s+'@aggTrade');
    ws.onmessage=function(e){if(g!==gen)return;got=true;var m=JSON.parse(e.data);
      if(m.e==='kline')onKline([m.k.t,+m.k.o,+m.k.h,+m.k.l,+m.k.c,+m.k.v]);else if(m.e==='aggTrade'){pushTrade(m.T,+m.p,+m.p*+m.q,m.m?0:1);var L=S.k[S.k.length-1];if(L){L[4]=+m.p;L[2]=Math.max(L[2],L[4]);L[3]=Math.min(L[3],L[4]);(S.tick[sym]||(S.tick[sym]={})).p=L[4];}touch();}
      else if(m.bids)onDepth(m);};
    ws.onclose=ws.onerror=function(){if(g===gen){ws=null;poll();}};
    setTimeout(function(){if(g===gen&&!got){try{ws.onclose=null;ws.close()}catch(e){}ws=null;poll();}},5000);}catch(e){poll();}}
function loadTrending(){return getJSON(GT+'/trending_pools?page=1&include=base_token',8000).then(function(r){var tokens={},seen={},out=[];(r.included||[]).forEach(function(t){tokens[t.id]=t.attributes});
    r.data.forEach(function(p){var x=poolRow(p,tokens);if(seen[x.addr]||!x.price)return;seen[x.addr]=1;out.push(x)});if(!out.length)return;
    var old={};S.memes.forEach(function(m){old[m.addr]=m});out=out.slice(0,12);
    out.forEach(function(m){var o=old[m.addr];if(!o)log('new on the trending list: '+esc(m.sym)+' <span class="'+cl(m.h1)+'">'+pc(m.h1)+' 1h</span>');
      else if(Math.abs(m.m5)>=6)log(esc(m.sym)+' moved <span class="'+cl(m.m5)+'">'+pc(m.m5)+'</span> in 5 minutes');});
    S.memes=out;if(S.live.gt!==true)log('connected: '+out.length+' trending Solana pools','up');S.live.gt=true;
    if(S.meme){var c=out.filter(function(x){return x.addr===S.meme.addr})[0];if(c)S.meme=c;}buildGraph();touch();});}
function startMeme(){var g=gen,m=S.meme,seenT=0;S.k=[];S.book=null;S.note='';touch();
  function candles(){return getJSON(GT+'/pools/'+m.pool+'/ohlcv/minute?aggregate=1&limit=240',8000).then(function(r){if(g!==gen)return;
      setK(r.data.attributes.ohlcv_list.map(function(x){return [x[0]*1000,+x[1],+x[2],+x[3],+x[4],+x[5]]}).reverse());S.live.gt=true;});}
  function trades(){return getJSON(GT+'/pools/'+m.pool+'/trades',8000).then(function(r){if(g!==gen)return;gtTrades(r).forEach(function(x){if(x[0]>seenT){seenT=x[0];pushTrade(x[0],x[1],x[2],x[3])}});touch();});}
  candles().then(function(){if(g!==gen)return;log('loaded '+esc(m.sym)+' pool candles','up');every(30000,function(){candles().catch(function(){})});
    setTimeout(function(){if(g===gen)trades().catch(function(){})},1500);every(30000,function(){trades().catch(function(){})});
    if(S.info[m.addr]===undefined)setTimeout(function(){getJSON(GT+'/tokens/'+m.addr+'/info',8000).then(function(r){S.info[m.addr]=infoRow(r);touch()}).catch(function(){S.info[m.addr]=null;touch()})},3000);
  }).catch(function(){if(g!==gen)return;S.live.gt=false;var sm=(SNAP.memes||[]).filter(function(x){return x.addr===m.addr})[0]||{};
    if(sm.info!==undefined)S.info[m.addr]=sm.info;else if(S.info[m.addr]===undefined)S.info[m.addr]=null;
    S.note=(sm.k||[]).length?'Replaying a snapshot from '+snapWhen()+'; the live feed is not reachable here. ':'No snapshot candles were baked in for this pool. ';
    log('memecoin feed not reachable: '+((sm.k||[]).length?'replaying the snapshot':'nothing to replay'),'amb');replay(sm.k||[],sm.tr||[],null);});}
function select(kind,x){stopSel();S.kind=kind;if(kind==='major')S.sym=x;else S.meme=x;S.tape=[];S.flow={};tapeQ=[];$('tape').innerHTML='';avgN=avgS=0;S.cone=null;
  $('t-info').textContent=kind==='major'?'every Binance trade':'swaps in this pool';markSel();orbit.idle=0;if(kind==='major')startMajor();else startMeme();}
$('tk').addEventListener('click',function(e){var b=e.target.closest('button');if(b)select('major',b.getAttribute('data-s'));});
function tickAll(){getJSON(BIN+'/ticker/24hr?symbols='+encodeURIComponent(JSON.stringify(D.majors.map(function(m){return m[0]})))).then(function(r){
    r.forEach(function(x){S.tick[x.symbol]={p:+x.lastPrice,ch:+x.priceChangePercent}});ticker();nodes.forEach(function(n){if(n.major){var t=S.tick[n.major];n.sp.material.color.setHex(t.ch>=0?UP:DN);}});}).catch(function(){});}

/* ---------- pointer ---------- */
function orbitCtl(el,o,pick,click){var P={},pin=0,mv=0;
  el.addEventListener('pointerdown',function(e){P[e.pointerId]=[e.clientX,e.clientY];mv=0;o.drag=true;o.idle=0;try{el.setPointerCapture(e.pointerId)}catch(x){}});
  el.addEventListener('pointermove',function(e){var p=P[e.pointerId],ids=Object.keys(P);if(!p){pick(e,false);return;}var dx=e.clientX-p[0],dy=e.clientY-p[1];mv+=Math.abs(dx)+Math.abs(dy);P[e.pointerId]=[e.clientX,e.clientY];o.idle=0;
    if(ids.length===2){var a=P[ids[0]],b=P[ids[1]],d=Math.hypot(a[0]-b[0],a[1]-b[1]);if(pin)o.dist=Math.max(60,Math.min(320,o.dist*pin/d));pin=d;return;}
    o.az-=dx*.006;o.el=Math.max(.04,Math.min(1.3,o.el+dy*.005));});
  function up(e){var was=P[e.pointerId];delete P[e.pointerId];pin=0;o.drag=Object.keys(P).length>0;if(was&&mv<6)pick(e,true);}
  el.addEventListener('pointerup',up);el.addEventListener('pointercancel',up);el.addEventListener('pointerleave',function(){pick(null,false)});
  el.addEventListener('wheel',function(e){e.preventDefault();o.dist=Math.max(60,Math.min(320,o.dist*(e.deltaY>0?1.08:.93)));o.idle=0;},{passive:false});}
var ray=new THREE.Raycaster(),ptr=new THREE.Vector2();
function cast(e,el,c,objs){var r=el.getBoundingClientRect();ptr.set((e.clientX-r.left)/r.width*2-1,-((e.clientY-r.top)/r.height)*2+1);ray.setFromCamera(ptr,c);var h=ray.intersectObjects(objs)[0];
  return h?{o:h.object,x:e.clientX-r.left,y:e.clientY-r.top}:null;}
function tipAt(tip,host,h,html){if(!h){tip.hidden=true;return;}tip.innerHTML=html;tip.hidden=false;var w=tip.offsetWidth,ht=tip.offsetHeight;
  tip.style.left=Math.max(6,Math.min(host.clientWidth-w-6,h.x+14))+'px';tip.style.top=Math.max(6,Math.min(host.clientHeight-ht-6,h.y-ht-10))+'px';}
orbitCtl(cv,orbit,function(e){var tip=$('tip');if(!e){tip.hidden=true;return;}var h=cast(e,cv,cam,bodies.concat(wicks,vols).filter(function(o){return o.visible})),c=h&&view.shown[h.o.userData.i];
  tipAt(tip,stage,c?h:null,c?'<span>'+hms(c[0]).slice(0,5)+'</span><br>open '+fp(c[1])+'<br>high '+fp(c[2])+'<br>low '+fp(c[3])+'<br>close '+fp(c[4])+'<br><span>volume</span> '+fq(c[5]):'');});
orbitCtl(cv2,o2,function(e,click){var tip=$('tip2');if(!e){tip.hidden=true;return;}var h=cast(e,cv2,cam2,nodes.map(function(n){return n.sp})),n=h&&h.o.userData.n,html='';
  if(n){if(n.meme){var m=n.meme;html=esc(m.sym)+' <span>'+esc(m.name)+'</span><br>'+fp(m.price)+'<br><span>1h</span> '+pc(m.h1)+' <span>24h</span> '+pc(m.h24)+'<br><span>volume</span> '+fm(m.vol)+' <span>liquidity</span> '+fm(m.liq)+'<br><span>trades, 5 min</span> '+m.tx5;}
    else if(n.major){var t=S.tick[n.major]||{};html=n.label+'<br>'+fp(t.p)+'<br><span>24h</span> '+pc(t.ch);}else html=n.label+'<br><span>'+(n.id==='SOL'?'what the pools are priced in':'exchange')+'</span>';
    if(click){if(n.meme)select('meme',n.meme);else if(n.major)select('major',n.major);}}
  tipAt(tip,gHost,n?h:null,html);});

/* ---------- loop ---------- */
new ResizeObserver(function(){fit(R,cam,stage);fit(R2,cam2,gHost);touch();}).observe(document.body);fit(R,cam,stage);fit(R2,cam2,gHost);
var t0=performance.now();
function frame(t){requestAnimationFrame(frame);var dt=Math.min(.1,(t-t0)/1000);t0=t;orbit.idle+=dt;
  var sway=reduce||orbit.drag||orbit.idle<4?0:Math.sin(t/6000)*.1,az=orbit.az+sway,ce=Math.cos(orbit.el),d=orbit.dist*(cam.aspect<1.2?1.5:1);
  cam.position.set(6+d*Math.sin(az)*ce,22+d*Math.sin(orbit.el),d*Math.cos(az)*ce);cam.lookAt(6,22,0);
  if(orb.visible&&!reduce){var pu=1+.18*Math.sin(t/300);orb.scale.set(16*pu,16*pu,1);var rs=1+((t/900)%1)*1.6;ring.scale.set(rs,rs,1);ring.material.opacity=.7*(1-((t/900)%1));ring.quaternion.copy(cam.quaternion);
    beam.material.opacity=.4+.15*Math.sin(t/500);cone.material.opacity=.11+.04*Math.sin(t/700);}
  R.render(scene,cam);overlay();graphFrame(t,dt);}
setInterval(function(){var d=new Date();$('clock').textContent=two(d.getUTCHours())+':'+two(d.getUTCMinutes())+':'+two(d.getUTCSeconds())+' UTC';},1000);
ticker();paper();studies();positions();pxAll();setInterval(pxAll,15000);buildGraph();log('page loaded: paper only, no orders can be placed','mu');
select('major',S.sym);tickAll();setInterval(tickAll,10000);
loadTrending().catch(function(){S.live.gt=false;log('trending pools not reachable: showing the '+snapWhen()+' snapshot','amb');});
setInterval(function(){loadTrending().catch(function(){})},90000);
requestAnimationFrame(frame);
})();
</script>
"""
