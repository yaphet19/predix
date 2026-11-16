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
    )


def info_row(d: dict | None) -> dict | None:
    if not d or "data" not in d:
        return None
    a = d["data"]["attributes"]
    h = a.get("holders") or {}
    return dict(mint=a.get("mint_authority"), freeze=a.get("freeze_authority"), honeypot=a.get("is_honeypot"),
                top10=_f((h.get("distribution_percentage") or {}).get("top_10"), 1), holders=h.get("count"),
                score=_f(a.get("gt_score"), 0), dev=_f(a.get("developer_holding_percentage"), 1))


def snapshot(depth_frames: int = 24, meme_detail: int = 6) -> dict:
    """What the page falls back to when it cannot reach the feeds. Holes are left as holes, never filled in."""
    majors = {}
    for sym, _ in MAJORS:
        k = _get(f"{BINANCE}/klines?symbol={sym}&interval=1m&limit=120", tries=2) or []
        majors[sym] = dict(k=[[r[0]] + [_f(x) for x in r[1:6]] for r in k], depth=[])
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
            o = _get(f"{GECKO}/pools/{m['pool']}/ohlcv/minute?aggregate=1&limit=120")
            if o:
                rows = o["data"]["attributes"]["ohlcv_list"]
                m["k"] = [[int(r[0]) * 1000] + [_f(x) for x in r[1:6]] for r in reversed(rows)]
            time.sleep(2.5)
            m["info"] = info_row(_get(f"{GECKO}/tokens/{m['addr']}/info"))
    return dict(t=int(time.time() * 1000), majors=majors, memes=memes)


def verdict() -> dict:
    """The paper-trading result, shown beside the live market so the page cannot be mistaken for advice."""
    try:
        from .report3d import data
        d = data()
        s = {x["key"]: x for x in d["series"]}
        if "memecoin_rules" in s and "hold_btc" in s:
            days = round((d["ts"][-1] - d["ts"][0]) / 86_400_000) if d["ts"] else 0
            return dict(sys=round(s["memecoin_rules"]["ret"] * 100, 1), btc=round(s["hold_btc"]["ret"] * 100, 1),
                        n=d["n"], win=round(d["wins"] / d["n"] * 100) if d["n"] else 0, days=days)
    except Exception:  # noqa: BLE001 - the page still works without a database
        pass
    return {}


def build(standalone: bool = True, out: Path | None = None, snap: dict | None = None) -> Path:
    snap = snap if snap is not None else snapshot()
    now = datetime.now(timezone.utc)
    payload = json.dumps(dict(snap=snap, verdict=verdict(), majors=MAJORS), separators=(",", ":")).replace("</", "<\\/")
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
:root{--bg:#060a11;--surface:#0e1522;--line:#1c2738;--ink:#dbe6f5;--muted:#8493aa;--dim:#5b6a82;
--up:#199e70;--dn:#d95926;--acc:#3987e5;--warn:#c98500;color-scheme:dark;
--mono:"IBM Plex Mono",ui-monospace,Menlo,Consolas,monospace;--sans:"IBM Plex Sans",system-ui,-apple-system,"Segoe UI",sans-serif}
body{background:var(--bg);color:var(--ink);font:15px/1.5 var(--sans);margin:0}
.wrap{max-width:1180px;margin:0 auto;padding-block:18px 40px;
padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px))}
h1{font:600 20px/1.2 var(--sans);margin:0;letter-spacing:.01em}
h1 span{color:var(--muted);font-weight:400;font-size:14px;margin-left:10px}
h2{font:600 13px/1.3 var(--sans);letter-spacing:.08em;text-transform:uppercase;color:var(--muted);margin:0 0 10px}
.top{display:flex;flex-wrap:wrap;gap:10px;align-items:center;justify-content:space-between;margin-bottom:14px}
.chip{font:500 12px/1 var(--mono);padding:7px 10px;border:1px solid var(--line);border-radius:999px;color:var(--muted);white-space:nowrap}
.chip i{display:inline-block;width:7px;height:7px;border-radius:50%;background:var(--dim);margin-right:7px;vertical-align:1px}
.chip.live{color:var(--ink)}.chip.live i{background:var(--up);box-shadow:0 0 8px var(--up);animation:pulse 1.6s infinite}
.chip.replay i{background:var(--warn)}
@keyframes pulse{50%{opacity:.35}}
.bar{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-bottom:10px}
.seg{display:inline-flex;border:1px solid var(--line);border-radius:9px;overflow:hidden;background:var(--surface)}
.seg button{all:unset;cursor:pointer;padding:9px 14px;font:500 13px/1 var(--sans);color:var(--muted)}
.seg button[aria-pressed=true]{background:#182437;color:var(--ink)}
.seg button:focus-visible,.syms button:focus-visible{outline:2px solid var(--acc);outline-offset:-2px}
.syms{display:flex;gap:6px;overflow-x:auto;padding-bottom:4px;margin-bottom:10px;scrollbar-width:thin}
.syms button{all:unset;cursor:pointer;flex:none;padding:7px 11px;border:1px solid var(--line);border-radius:8px;
font:500 12.5px/1.25 var(--mono);color:var(--muted);background:var(--surface);text-align:left}
.syms button b{display:block;color:var(--ink);font-weight:500}
.syms button[aria-pressed=true]{border-color:var(--acc);background:#132034}
.syms .u{color:var(--up)}.syms .d{color:var(--dn)}
.stage{position:relative;border:1px solid var(--line);border-radius:14px;overflow:hidden;background:#04070c;
aspect-ratio:16/9;max-width:100%;min-height:340px;touch-action:none}
@media(max-width:640px){.stage{aspect-ratio:4/5}}
.stage canvas{display:block;width:100%;height:100%}
.stage::after{content:"";position:absolute;inset:0;pointer-events:none;
background:repeating-linear-gradient(0deg,rgba(255,255,255,.028) 0 1px,transparent 1px 3px),
radial-gradient(ellipse at center,transparent 55%,rgba(0,0,0,.6) 100%)}
.hud{position:absolute;left:14px;top:12px;pointer-events:none;z-index:2}
.hud .s{font:500 12px/1 var(--mono);color:var(--muted);letter-spacing:.08em;text-transform:uppercase}
.hud .p{font:500 30px/1.15 var(--mono);margin-top:6px;text-shadow:0 0 18px rgba(57,135,229,.45)}
.hud .c{font:500 13px/1 var(--mono);margin-top:4px;color:var(--muted)}
.hud .c b{font-weight:500}.up{color:var(--up)}.dn{color:var(--dn)}
.cap{position:absolute;left:14px;right:14px;bottom:10px;font:400 12px/1.4 var(--sans);color:var(--muted);pointer-events:none;z-index:2}
.lbl{position:absolute;font:500 11px/1 var(--mono);color:var(--muted);pointer-events:none;white-space:nowrap;z-index:1;
transform:translate(-50%,-50%)}
.lbl.last{color:var(--ink);background:#132034;border:1px solid var(--acc);padding:3px 5px;border-radius:4px;transform:translate(0,-50%)}
.lbl.tw{color:var(--ink)}
.tip{position:absolute;z-index:3;pointer-events:none;background:rgba(10,16,27,.94);border:1px solid var(--line);border-radius:8px;
padding:8px 10px;font:400 12px/1.5 var(--mono);color:var(--ink);white-space:nowrap}
.tip span{color:var(--muted)}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:12px;margin-top:12px}
.card{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:14px 16px;min-width:0}
.tiles{display:grid;grid-template-columns:repeat(2,1fr);gap:10px}
.tile .k{font-size:12px;color:var(--muted)}.tile .v{font:500 17px/1.3 var(--mono)}
.risk{list-style:none;margin:0;padding:0;font-size:13.5px}
.risk li{display:flex;justify-content:space-between;gap:10px;padding:5px 0;border-bottom:1px solid var(--line)}
.risk li:last-child{border:0}.risk .t{font:500 12px/1.6 var(--mono);white-space:nowrap}
.t.ok{color:var(--up)}.t.fail{color:var(--dn)}.t.na{color:var(--muted)}
.verd{margin-top:10px;padding:9px 11px;border-radius:8px;font-size:13.5px;border:1px solid var(--line)}
.verd.fail{border-color:var(--dn)}.verd b{font-weight:600}
p{margin:0 0 8px}.small{font-size:13px;color:var(--muted)}
details{margin-top:12px}summary{cursor:pointer;color:var(--muted);font-size:13px}
.tw-wrap{overflow-x:auto}table{border-collapse:collapse;font:400 12px/1.5 var(--mono);margin-top:8px;width:100%}
td,th{padding:3px 10px 3px 0;text-align:right;border-bottom:1px solid var(--line)}th{color:var(--muted);font-weight:500}
td:first-child,th:first-child{text-align:left}
@media(prefers-reduced-motion:reduce){.chip.live i{animation:none}}
</style>
<div class="wrap">
<div class="top"><h1>Predix Live<span>majors and memecoins, in 3D</span></h1>
<div style="display:flex;gap:8px;flex-wrap:wrap"><div class="chip" id="status"><i></i><span>connecting</span></div>
<div class="chip">Advisory only &middot; no trading</div></div></div>

<div class="bar">
<div class="seg" role="group" aria-label="Market"><button data-g="majors" aria-pressed="true">Majors</button><button data-g="memes" aria-pressed="false">Memecoins</button></div>
<div class="seg" role="group" aria-label="View" id="views"></div>
</div>
<div class="syms" id="syms"></div>

<div class="stage" id="stage"><canvas id="cv"></canvas>
<div class="hud"><div class="s" id="h-s"></div><div class="p" id="h-p">&nbsp;</div><div class="c" id="h-c"></div></div>
<div class="cap" id="cap"></div><div class="tip" id="tip" hidden></div></div>

<div class="grid">
<div class="card"><h2 id="t-title">This window</h2><div class="tiles" id="tiles"></div></div>
<div class="card" id="riskcard" hidden><h2>Quick risk screen</h2><ul class="risk" id="risk"></ul><div class="verd" id="verd"></div></div>
<div class="card"><h2>What Predix found</h2><div id="found"></div>
<p class="small">This page shows the market. It does not tell you what to buy, and it cannot trade: it holds no keys and connects to no wallet.</p></div>
</div>
<details><summary>The last 15 candles as a table</summary><div class="tw-wrap" id="tbl"></div></details>
<p class="small" style="margin-top:14px">Majors: Binance public market data. Memecoins: GeckoTerminal trending Solana pools.
Snapshot baked __NOW__; drag to turn, scroll or pinch to zoom.</p>
</div>
<script type="application/json" id="px-data">__DATA__</script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
(function(){
var D=JSON.parse(document.getElementById('px-data').textContent),SNAP=D.snap,$=function(i){return document.getElementById(i)};
var BIN='https://data-api.binance.vision/api/v3',WS='wss://data-stream.binance.vision/ws/',GT='https://api.geckoterminal.com/api/v2/networks/solana';
var UP=0x199e70,DN=0xd95926,ACC=0x3987e5,N=90,W=120,H=44;
var S={group:'majors',view:'candles',sym:D.majors[0][0],meme:null,live:{majors:null,memes:null},k:[],depth:[],memes:(SNAP.memes||[]).slice(),
       info:{},note:''};
var timers=[],ws=null,gen=0,reduce=matchMedia('(prefers-reduced-motion:reduce)').matches;

/* ---------- formatting ---------- */
function fp(v){if(v==null||!isFinite(v))return '–';var a=Math.abs(v);
  if(a>=1000)return '$'+v.toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2});
  if(a>=1)return '$'+v.toFixed(a>=100?2:3);if(a>=0.01)return '$'+v.toFixed(4);
  var e=Math.floor(Math.log10(a));return '$'+v.toFixed(Math.min(12,2-e));}
function fm(v){if(v==null||!isFinite(v))return '–';var a=Math.abs(v);
  return '$'+(a>=1e9?(v/1e9).toFixed(2)+'B':a>=1e6?(v/1e6).toFixed(2)+'M':a>=1e3?(v/1e3).toFixed(1)+'K':v.toFixed(0));}
function fq(v){var a=Math.abs(v);return a>=1e9?(v/1e9).toFixed(2)+'B':a>=1e6?(v/1e6).toFixed(2)+'M':a>=1e3?(v/1e3).toFixed(1)+'K':v.toFixed(a>=10?1:3);}
function pc(v){return v==null||!isFinite(v)?'–':(v>=0?'+':'−')+Math.abs(v).toFixed(2)+'%';}
function cls(v){return v>=0?'up':'dn';}
function hm(t){var d=new Date(t);return ('0'+d.getHours()).slice(-2)+':'+('0'+d.getMinutes()).slice(-2);}
function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]});}
function age(iso){if(!iso)return null;return (Date.now()-Date.parse(iso))/36e5;}
function fage(h){return h==null?'–':h<48?h.toFixed(0)+' hours':(h/24).toFixed(0)+' days';}

/* ---------- network ---------- */
function getJSON(url,ms){var c=new AbortController(),t=setTimeout(function(){c.abort()},ms||6000);
  return fetch(url,{signal:c.signal,headers:{accept:'application/json'}}).then(function(r){clearTimeout(t);
    if(!r.ok)throw new Error('http '+r.status);return r.json()});}
function every(ms,fn){timers.push(setInterval(fn,ms));}
function stopAll(){timers.forEach(clearInterval);timers=[];if(ws){try{ws.onclose=null;ws.close()}catch(e){}ws=null}gen++;}
function poolRow(p,tokens){var a=p.attributes,tid=p.relationships.base_token.data.id,tok=tokens[tid]||{},c=a.price_change_percentage||{},
  tx=(a.transactions||{}).h1||{},v=a.volume_usd||{};
  return {pool:a.address,addr:tid.split('_').slice(1).join('_'),sym:String(tok.symbol||(a.name||'?').split(' / ')[0]).slice(0,12),
    name:String(tok.name||'').slice(0,40),price:+a.base_token_price_usd,m5:+c.m5,h1:+c.h1,h24:+c.h24,vol:+v.h24,liq:+a.reserve_in_usd,
    fdv:+a.fdv_usd,created:a.pool_created_at,buys:tx.buys,sells:tx.sells};}
function infoRow(d){var a=d.data.attributes,h=a.holders||{},dp=h.distribution_percentage||{};
  return {mint:a.mint_authority,freeze:a.freeze_authority,honeypot:a.is_honeypot,top10:dp.top_10!=null?+dp.top_10:null,holders:h.count,
    score:a.gt_score!=null?Math.round(a.gt_score):null,dev:a.developer_holding_percentage!=null?+a.developer_holding_percentage:null};}

/* ---------- three ---------- */
var stage=$('stage'),cv=$('cv'),R=new THREE.WebGLRenderer({canvas:cv,antialias:true,alpha:false});
R.setPixelRatio(Math.min(devicePixelRatio||1,2));R.setClearColor(0x04070c,1);
var scene=new THREE.Scene();scene.fog=new THREE.Fog(0x04070c,150,330);
var cam=new THREE.PerspectiveCamera(38,16/9,1,800);
scene.add(new THREE.AmbientLight(0xffffff,.55));var dl=new THREE.DirectionalLight(0xffffff,.7);dl.position.set(40,90,80);scene.add(dl);
var floor=new THREE.GridHelper(260,52,0x1c3a5c,0x12223a);scene.add(floor);
var wall=new THREE.GridHelper(260,52,0x16304e,0x0e1b2e);wall.rotation.x=Math.PI/2;wall.position.set(0,0,-24);scene.add(wall);
var box=new THREE.BoxGeometry(1,1,1);
function mat(c,e){return new THREE.MeshLambertMaterial({color:c,emissive:c,emissiveIntensity:e==null?.55:e});}
var mUp=mat(UP),mDn=mat(DN),mUpV=mat(UP,.2),mDnV=mat(DN,.2),mSel=mat(ACC,.8);
mUpV.transparent=mDnV.transparent=true;mUpV.opacity=mDnV.opacity=.55;
var gC=new THREE.Group(),gD=new THREE.Group(),gF=new THREE.Group();scene.add(gC,gD,gF);
var bodies=[],wicks=[],vols=[];
for(var i=0;i<N;i++){var b=new THREE.Mesh(box,mUp),w=new THREE.Mesh(box,mUp),v=new THREE.Mesh(box,mUpV);b.userData.i=w.userData.i=v.userData.i=i;
  bodies.push(b);wicks.push(w);vols.push(v);gC.add(b,w,v);}
var lastLine=new THREE.Mesh(box,new THREE.MeshBasicMaterial({color:ACC,transparent:true,opacity:.7}));gC.add(lastLine);
var glow=new THREE.Mesh(box,new THREE.MeshBasicMaterial({color:ACC,transparent:true,opacity:.22,blending:THREE.AdditiveBlending,depthWrite:false}));gC.add(glow);
/* depth surface: 40 price levels across, 44 moments deep */
var DC=40,DR=44,DD=70,dGeo=new THREE.PlaneGeometry(W,DD,DC-1,DR-1);dGeo.rotateX(-Math.PI/2);
dGeo.setAttribute('color',new THREE.BufferAttribute(new Float32Array(DC*DR*3),3));
var dMesh=new THREE.Mesh(dGeo,new THREE.MeshBasicMaterial({vertexColors:true,side:THREE.DoubleSide}));
var dWire=new THREE.Mesh(dGeo,new THREE.MeshBasicMaterial({color:0x04070c,wireframe:true,transparent:true,opacity:.35}));
dMesh.position.z=dWire.position.z=8;dWire.position.y=.05;gD.add(dMesh,dWire);
var towers=[];for(i=0;i<12;i++){var t=new THREE.Mesh(box,mUp);t.userData.i=i;towers.push(t);gF.add(t);}
var labels=[];function label(c){var e=document.createElement('div');e.className='lbl'+(c?' '+c:'');e.hidden=true;stage.appendChild(e);labels.push(e);return e;}
var lHi=label(),lLo=label(),lLast=label('last'),lBid=label(),lAsk=label(),lNow=label(),lThen=label(),lT=[];
for(i=0;i<12;i++)lT.push(label('tw'));
var orbit={az:-.42,el:.36,dist:138,tx:0,ty:20,drag:false,idle:0};
function size(){var w=stage.clientWidth,h=stage.clientHeight;R.setSize(w,h,false);cam.aspect=w/h;cam.fov=w/h<1?56:38;cam.updateProjectionMatrix();}
new ResizeObserver(size).observe(stage);size();
function place(el,x,y,z,txt){var v=new THREE.Vector3(x,y,z).project(cam);if(v.z>1){el.hidden=true;return null;}
  var px=(v.x+1)/2*stage.clientWidth,py=(1-v.y)/2*stage.clientHeight;el.style.left=px+'px';el.style.top=py+'px';
  if(txt!=null)el.textContent=txt;el.hidden=false;return [px,py];}

/* ---------- drawing ---------- */
var view={lo:0,hi:1,shown:[]};
function yOf(p){return 2+(p-view.lo)/(view.hi-view.lo||1)*H;}
function drawCandles(){var k=S.k.slice(-N),n=k.length,step=W/N,lo=Infinity,hi=-Infinity,mv=0;view.shown=k;
  k.forEach(function(c){lo=Math.min(lo,c[3]);hi=Math.max(hi,c[2]);mv=Math.max(mv,c[5])});
  if(hi<=lo){hi=lo*1.001+1e-12;}view.lo=lo;view.hi=hi;
  for(var i=0;i<N;i++){var c=k[i],b=bodies[i],w=wicks[i],v=vols[i];b.visible=w.visible=v.visible=!!c;if(!c)continue;
    var x=(i-(N-1)/2)*step+(N-n)*step/2*0,up=c[4]>=c[1],yo=yOf(c[1]),yc=yOf(c[4]),yh=yOf(c[2]),yl=yOf(c[3]);
    b.material=w.material=up?mUp:mDn;v.material=up?mUpV:mDnV;
    b.position.set(x,(yo+yc)/2,0);b.scale.set(step*.68,Math.max(Math.abs(yc-yo),.18),step*.68);
    w.position.set(x,(yh+yl)/2,0);w.scale.set(step*.12,Math.max(yh-yl,.18),step*.12);
    var vh=mv?Math.max(c[5]/mv*11,.08):.08;v.position.set(x,vh/2,16);v.scale.set(step*.68,vh,3);}
  if(n){var L=k[n-1],lx=(n-1-(N-1)/2)*step,ly=yOf(L[4]);lastLine.visible=glow.visible=true;
    lastLine.position.set(0,ly,0);lastLine.scale.set(W+8,.12,.12);
    glow.position.copy(bodies[n-1].position);glow.scale.copy(bodies[n-1].scale).multiplyScalar(1.9);view.lx=lx;view.ly=ly;}
  else lastLine.visible=glow.visible=false;}
function drawDepth(){var fr=S.depth,pos=dGeo.attributes.position,col=dGeo.attributes.color,mx=0,r,c;
  var rows=[];for(r=0;r<DR;r++){var f=fr[fr.length-1-r],row=null;if(f){row=new Float32Array(DC);var s=0,j;
      for(j=0;j<20;j++){s+=(f.b[j]?f.b[j][1]:0);row[19-j]=s;}s=0;for(j=0;j<20;j++){s+=(f.a[j]?f.a[j][1]:0);row[20+j]=s;}
      mx=Math.max(mx,row[0],row[DC-1]);}rows.push(row);}
  for(r=0;r<DR;r++){var vr=DR-1-r;/* plane row 0 is the far edge; newest moment sits at the front */
    for(c=0;c<DC;c++){var idx=vr*DC+c,h=rows[r]&&mx?rows[r][c]/mx:0;pos.setY(idx,h*34+.2);
      var bid=c<20,k=.25+.75*h,fade=1-.55*(r/DR);
      col.setXYZ(idx,(bid?.10:.85)*k*fade,(bid?.62:.35)*k*fade,(bid?.44:.15)*k*fade);}}
  pos.needsUpdate=col.needsUpdate=true;dGeo.computeBoundingSphere();}
function drawField(){var m=S.memes.slice(0,12),lv=m.map(function(x){return Math.log10(Math.max(x.vol||1,1))}),lo=Math.min.apply(0,lv),hi=Math.max.apply(0,lv);
  var cols=Math.ceil(m.length/2)||1;
  towers.forEach(function(t,i){var x=m[i];t.visible=!!x;if(!x)return;var h=5+33*((lv[i]-lo)/((hi-lo)||1)),row=i%2,cx=Math.floor(i/2);
    t.material=S.meme&&S.meme.addr===x.addr?mSel:(x.h1>=0?mUp:mDn);
    t.position.set((cx-(cols-1)/2)*(150/cols)+(row?6:-6),h/2,row?20:-16);t.scale.set(8,h,8);t.userData.h=h;});}
function redraw(){gC.visible=S.view==='candles';gD.visible=S.view==='depth';gF.visible=S.view==='field';
  if(gC.visible)drawCandles();if(gD.visible)drawDepth();if(gF.visible)drawField();hud();}
function overlay(){labels.forEach(function(l){l.hidden=true});
  if(S.view==='candles'&&view.shown.length){place(lHi,-W/2-4,yOf(view.hi),0,fp(view.hi));place(lLo,-W/2-4,yOf(view.lo),0,fp(view.lo));
    var k=view.shown,p=place(lLast,W/2+5,view.ly,0,fp(k[k.length-1][4]));
    if(p&&p[0]>stage.clientWidth-lLast.offsetWidth-6)lLast.style.left=(stage.clientWidth-lLast.offsetWidth-6)+'px';}
  if(S.view==='depth'&&S.depth.length){var f=S.depth[S.depth.length-1];
    place(lBid,-W/4,-1,8+DD/2+5,'bids ← '+fp(f.b[0][0]));place(lAsk,W/4,-1,8+DD/2+5,fp(f.a[0][0])+' → asks');
    place(lNow,-W/2-6,1,8+DD/2,'now');place(lThen,-W/2-6,1,8-DD/2,'earlier');}
  if(S.view==='field'){var used=[];S.memes.slice(0,12).forEach(function(x,i){var t=towers[i],el=lT[i];
      var p=place(el,t.position.x,t.userData.h+3,t.position.z,x.sym);if(!p)return;
      var w=el.offsetWidth+8,r=[p[0]-w/2,p[1]-9,p[0]+w/2,p[1]+9];
      if(used.some(function(u){return r[0]<u[2]&&r[2]>u[0]&&r[1]<u[3]&&r[3]>u[1]}))el.hidden=true;else used.push(r);});}}

/* ---------- side panels ---------- */
function setStatus(){var live=S.live[S.group],el=$('status');el.className='chip '+(live?'live':live===false?'replay':'');
  el.lastChild.textContent=live?'live':live===false?'snapshot replay':'connecting';}
function hud(){var k=S.k,last=k.length?k[k.length-1][4]:null,first=k.length?k[Math.max(0,k.length-60)][1]:null,ch=last&&first?(last/first-1)*100:null;
  var name=S.group==='majors'?S.sym.replace('USDT',' / USDT'):(S.meme?S.meme.sym+' / SOL pool':'');
  $('h-s').textContent=S.view==='field'?'Trending Solana pools':name;
  $('h-p').textContent=S.view==='field'?S.memes.length+' pools':fp(last);
  $('h-c').innerHTML=S.view==='field'||ch==null?'':'<b class="'+cls(ch)+'">'+pc(ch)+'</b> over the last hour';
  var cap={candles:'One candle per minute. The row of slabs in front is the volume traded in that minute.',
    depth:'The order book over time: 20 price levels each side of the mid price. Height is the total size waiting up to that level.',
    field:'One tower per trending pool. Height is 24-hour volume, on a log scale; colour is the last hour, green up and orange down. Tap a tower for its candles.'}[S.view];
  $('cap').textContent=(S.note?S.note+' ':'')+cap;setStatus();tiles();risk();table();}
function tile(k,v){return '<div class="tile"><div class="k">'+k+'</div><div class="v">'+v+'</div></div>';}
function tiles(){var k=S.k.slice(-N),h='';if(k.length){var hi=-Infinity,lo=Infinity,vol=0;k.forEach(function(c){hi=Math.max(hi,c[2]);lo=Math.min(lo,c[3]);vol+=c[5]});
    h=tile('High',fp(hi))+tile('Low',fp(lo))+tile('Range',pc((hi/lo-1)*100).replace('+',''));
    h+=S.group==='majors'?tile('Volume',fq(vol)+' '+S.sym.replace('USDT','')):tile('Volume',fm(vol));}
  if(S.group==='memes'&&S.meme){var m=S.meme;h+=tile('Liquidity',fm(m.liq))+tile('24h volume',fm(m.vol))+tile('24h change','<span class="'+cls(m.h24)+'">'+pc(m.h24)+'</span>')+
    tile('Buys / sells, 1h',(m.buys==null?'–':m.buys)+' / '+(m.sells==null?'–':m.sells));}
  if(S.group==='majors'&&S.depth.length){var f=S.depth[S.depth.length-1],sp=f.a[0][0]-f.b[0][0];h+=tile('Best bid',fp(f.b[0][0]))+tile('Best ask',fp(f.a[0][0]))+
    tile('Spread',(sp/f.b[0][0]*1e4).toFixed(2)+' bp');}
  $('t-title').textContent=k.length?'Last '+k.length+' minutes':'This window';$('tiles').innerHTML=h||'<p class="small">'+(S.view==='field'?'Pick a pool to see its candles and its risk screen.':'No candles for this market yet.')+'</p>';}
function risk(){var card=$('riskcard');card.hidden=!(S.group==='memes'&&S.meme);if(card.hidden)return;
  var m=S.meme,inf=S.info[m.addr],fails=0,rows=[];
  function row(name,val,state){if(state==='fail')fails++;rows.push('<li><span>'+name+'</span><span class="t '+state+'">'+esc(val)+'</span></li>');}
  row('Liquidity in the pool',fm(m.liq),m.liq==null?'na':m.liq<25000?'fail':'ok');
  var a=age(m.created);row('Pool age',fage(a),a==null?'na':a<24?'fail':'ok');
  if(inf){row('Can the creator mint more?',inf.mint==='no'?'no':inf.mint||'unknown',inf.mint==='no'?'ok':inf.mint==null||inf.mint==='unknown'?'na':'fail');
    row('Can the creator freeze wallets?',inf.freeze==='no'?'no':inf.freeze||'unknown',inf.freeze==='no'?'ok':inf.freeze==null||inf.freeze==='unknown'?'na':'fail');
    row('Held by the top 10 wallets',inf.top10==null?'unknown':inf.top10.toFixed(1)+'%',inf.top10==null?'na':inf.top10>40?'fail':'ok');
    row('Flagged as a honeypot',inf.honeypot||'unknown',inf.honeypot==='yes'?'fail':inf.honeypot==='no'?'ok':'na');
    if(inf.holders!=null)row('Holders',Number(inf.holders).toLocaleString('en-US'),'na');
  }else row('Mint, freeze and holder facts',inf===null?'not available':'loading','na');
  $('risk').innerHTML=rows.join('');var v=$('verd');
  if(fails){v.className='verd fail';v.innerHTML='<b>Avoid.</b> '+fails+' check'+(fails>1?'s':'')+' failed. A token that fails a safety check is not considered at all.';}
  else{v.className='verd';v.innerHTML='<b>No red flags in this quick screen.</b> That is not a reason to buy: these checks catch obvious traps, not bad trades.';}}
function table(){var k=S.k.slice(-15).reverse();if(!k.length){$('tbl').innerHTML='';return;}
  $('tbl').innerHTML='<table><thead><tr><th>Time</th><th>Open</th><th>High</th><th>Low</th><th>Close</th><th>Volume</th></tr></thead><tbody>'+
    k.map(function(c){return '<tr><td>'+hm(c[0])+'</td><td>'+fp(c[1])+'</td><td>'+fp(c[2])+'</td><td>'+fp(c[3])+'</td><td>'+fp(c[4])+'</td><td>'+fq(c[5])+'</td></tr>'}).join('')+'</tbody></table>';}
(function(){var v=D.verdict||{},h;if(v.sys!=null){var gap=v.btc-v.sys;
    h='<p>Over '+v.days+' days of paper trading, the memecoin system '+(v.sys<0?'lost ':'made ')+Math.abs(v.sys).toFixed(1)+'% across '+v.n+' trades, and '+v.win+'% of them made money. Holding Bitcoin '+(v.btc<0?'lost ':'made ')+Math.abs(v.btc).toFixed(1)+'%.</p><p><b>'+(gap>0?'Verdict: no-go. It did worse than doing nothing.':'It did better than holding Bitcoin over that window.')+'</b></p>';}
  else h='<p>No paper-trading result is attached to this build.</p>';$('found').innerHTML=h;})();

/* ---------- controls ---------- */
function symButtons(){var el=$('syms'),h='';
  if(S.group==='majors')h=D.majors.map(function(m){return '<button data-s="'+m[0]+'" aria-pressed="'+(S.sym===m[0])+'"><b>'+m[1]+'</b>USDT</button>'}).join('');
  else h=S.memes.length?S.memes.map(function(m,i){return '<button data-m="'+i+'" aria-pressed="'+(!!S.meme&&S.meme.addr===m.addr)+'"><b>'+esc(m.sym)+'</b><span class="'+(m.h1>=0?'u':'d')+'">'+pc(m.h1)+' 1h</span></button>'}).join(''):'<span class="small">No trending pools could be loaded.</span>';
  el.innerHTML=h;}
function viewButtons(){var vs=S.group==='majors'?[['candles','Candles'],['depth','Order book']]:[['field','Field'],['candles','Candles']];
  $('views').innerHTML=vs.map(function(v){return '<button data-v="'+v[0]+'" aria-pressed="'+(S.view===v[0])+'">'+v[1]+'</button>'}).join('');}
document.querySelector('[aria-label=Market]').addEventListener('click',function(e){var g=e.target.getAttribute('data-g');if(!g||g===S.group)return;
  S.group=g;S.view=g==='majors'?'candles':'field';[].forEach.call(this.children,function(b){b.setAttribute('aria-pressed',b.getAttribute('data-g')===g)});start();});
$('views').addEventListener('click',function(e){var v=e.target.getAttribute('data-v');if(!v)return;S.view=v;
  if(v==='candles'&&S.group==='memes'&&!S.meme&&S.memes.length){pickMeme(0);return;}viewButtons();redraw();});
$('syms').addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;
  if(b.hasAttribute('data-s')){S.sym=b.getAttribute('data-s');start();}else pickMeme(+b.getAttribute('data-m'));});
function pickMeme(i){S.meme=S.memes[i];S.view='candles';start();}

/* ---------- feeds ---------- */
function snapMajor(){return (SNAP.majors||{})[S.sym]||{k:[],depth:[]};}
function replay(full,frames){var g=gen,i=Math.min(full.length,Math.max(Math.floor(full.length*.6),Math.min(N,full.length)-30)),j=0;
  S.k=full.slice(0,i);S.depth=[];redraw();
  every(reduce?4000:1100,function(){if(g!==gen)return;if(i>=full.length){i=Math.max(1,Math.floor(full.length*.6));}
    i++;S.k=full.slice(0,i);if(S.view==='candles')drawCandles();hud();});
  if(frames&&frames.length)every(reduce?2500:450,function(){if(g!==gen)return;S.depth.push(frames[j++%frames.length]);if(S.depth.length>DR)S.depth.shift();
    if(S.view==='depth')drawDepth();});}
function startMajors(){var g=gen,sym=S.sym;S.k=[];S.depth=[];S.note='';redraw();
  getJSON(BIN+'/klines?symbol='+sym+'&interval=1m&limit='+N).then(function(r){if(g!==gen)return;S.live.majors=true;
    S.k=r.map(function(x){return [x[0],+x[1],+x[2],+x[3],+x[4],+x[5]]});redraw();stream(sym,g);
  }).catch(function(){if(g!==gen)return;S.live.majors=false;var s=snapMajor();
    S.note=s.k.length?'Replaying a snapshot taken '+new Date(SNAP.t).toUTCString().slice(5,22)+' UTC; this viewer blocks the live feed.':'The live feed is blocked here and no snapshot was baked in.';
    replay(s.k,s.depth);});}
function onKline(k){var c=[k.t,+k.o,+k.h,+k.l,+k.c,+k.v],L=S.k[S.k.length-1];if(L&&L[0]===c[0])S.k[S.k.length-1]=c;else if(!L||c[0]>L[0]){S.k.push(c);if(S.k.length>N+30)S.k.shift();}
  if(S.view==='candles')drawCandles();hud();}
var lastDepth=0;
function onDepth(d){var now=Date.now();if(now-lastDepth<400)return;lastDepth=now;
  S.depth.push({b:d.bids.map(function(x){return [+x[0],+x[1]]}),a:d.asks.map(function(x){return [+x[0],+x[1]]})});if(S.depth.length>DR)S.depth.shift();
  if(S.view==='depth'){drawDepth();tiles();}}
function stream(sym,g){var got=false,s=sym.toLowerCase();
  function poll(){if(g!==gen||timers.length)return;
    every(3000,function(){getJSON(BIN+'/klines?symbol='+sym+'&interval=1m&limit=2').then(function(r){if(g!==gen)return;
      r.forEach(function(x){onKline({t:x[0],o:x[1],h:x[2],l:x[3],c:x[4],v:x[5]})})}).catch(function(){})});
    every(1500,function(){getJSON(BIN+'/depth?symbol='+sym+'&limit=20').then(function(d){if(g===gen)onDepth(d)}).catch(function(){})});}
  try{ws=new WebSocket(WS+s+'@kline_1m/'+s+'@depth20@100ms');
    ws.onmessage=function(e){if(g!==gen)return;got=true;var m=JSON.parse(e.data);if(m.e==='kline')onKline(m.k);else if(m.bids)onDepth(m);};
    ws.onclose=ws.onerror=function(){if(g===gen){ws=null;poll();}};
    setTimeout(function(){if(g===gen&&!got){try{ws.onclose=null;ws.close()}catch(e){}ws=null;poll();}},5000);
  }catch(e){poll();}}
function loadTrending(g,first){return getJSON(GT+'/trending_pools?page=1&include=base_token',8000).then(function(r){if(g!==gen)return;
    var tokens={},seen={},out=[];(r.included||[]).forEach(function(t){tokens[t.id]=t.attributes});
    r.data.forEach(function(p){var x=poolRow(p,tokens);if(seen[x.addr]||!x.price)return;seen[x.addr]=1;out.push(x)});
    if(out.length){S.memes=out.slice(0,12);S.live.memes=true;if(S.meme){var cur=S.memes.filter(function(x){return x.addr===S.meme.addr})[0];if(cur)S.meme=cur;}}
    symButtons();if(S.view==='field'||first)redraw();});}
function memeCandles(g){var m=S.meme;return getJSON(GT+'/pools/'+m.pool+'/ohlcv/minute?aggregate=1&limit='+N,8000).then(function(r){if(g!==gen)return;
    S.k=r.data.attributes.ohlcv_list.map(function(x){return [x[0]*1000,+x[1],+x[2],+x[3],+x[4],+x[5]]}).reverse();S.live.memes=true;S.note='';redraw();});}
function startMemes(){var g=gen;S.k=[];S.depth=[];S.note='';redraw();
  function fallback(){if(g!==gen)return;S.live.memes=false;S.memes=(SNAP.memes||[]).slice();
    if(S.meme){var sm=S.memes.filter(function(x){return x.addr===S.meme.addr})[0];
      if(sm){S.meme=sm;if(sm.info!==undefined)S.info[sm.addr]=sm.info;}else if(S.info[S.meme.addr]===undefined)S.info[S.meme.addr]=null;
      var k=(sm&&sm.k)||[];S.note=k.length?'Replaying a snapshot taken '+new Date(SNAP.t).toUTCString().slice(5,22)+' UTC; the live feed is not reachable here.':'No snapshot candles were baked in for this pool.';
      symButtons();replay(k,null);}
    else{S.note=S.memes.length?'Showing a snapshot taken '+new Date(SNAP.t).toUTCString().slice(5,22)+' UTC; the live feed is not reachable here.':'';symButtons();redraw();}}
  if(!S.meme){loadTrending(g,true).catch(fallback);every(90000,function(){loadTrending(gen,false).catch(function(){})});return;}
  var m=S.meme;
  memeCandles(g).then(function(){if(g!==gen)return;
    every(30000,function(){memeCandles(gen).catch(function(){})});every(90000,function(){loadTrending(gen,false).catch(function(){})});
    if(S.info[m.addr]===undefined)setTimeout(function(){getJSON(GT+'/tokens/'+m.addr+'/info',8000).then(function(r){S.info[m.addr]=infoRow(r);risk()})
      .catch(function(){S.info[m.addr]=null;risk()})},1200);
  }).catch(fallback);}
function start(){stopAll();symButtons();viewButtons();orbit.idle=0;if(S.group==='majors')startMajors();else startMemes();}

/* ---------- pointer: orbit, hover, pick ---------- */
var ray=new THREE.Raycaster(),ptr=new THREE.Vector2(),tip=$('tip'),pts={},pinch=0,moved=0;
function hit(e){var r=cv.getBoundingClientRect();ptr.set((e.clientX-r.left)/r.width*2-1,-((e.clientY-r.top)/r.height)*2+1);ray.setFromCamera(ptr,cam);
  var set=S.view==='candles'?bodies.concat(wicks,vols):S.view==='field'?towers:[];var h=ray.intersectObjects(set.filter(function(o){return o.visible}))[0];
  return h?{i:h.object.userData.i,x:e.clientX-r.left,y:e.clientY-r.top}:null;}
function showTip(h){if(!h){tip.hidden=true;return;}var html='';
  if(S.view==='candles'){var c=view.shown[h.i];if(!c){tip.hidden=true;return;}
    html='<span>'+hm(c[0])+'</span><br>open '+fp(c[1])+'<br>high '+fp(c[2])+'<br>low '+fp(c[3])+'<br>close '+fp(c[4])+'<br><span>volume</span> '+fq(c[5]);}
  else{var m=S.memes[h.i];if(!m){tip.hidden=true;return;}
    html=esc(m.sym)+' <span>'+esc(m.name)+'</span><br>'+fp(m.price)+'<br><span>1h</span> '+pc(m.h1)+' <span>24h</span> '+pc(m.h24)+'<br><span>volume</span> '+fm(m.vol)+'<br><span>liquidity</span> '+fm(m.liq);}
  tip.innerHTML=html;tip.hidden=false;var w=tip.offsetWidth,ht=tip.offsetHeight;
  tip.style.left=Math.max(6,Math.min(stage.clientWidth-w-6,h.x+14))+'px';tip.style.top=Math.max(6,Math.min(stage.clientHeight-ht-6,h.y-ht-10))+'px';}
cv.addEventListener('pointerdown',function(e){pts[e.pointerId]=[e.clientX,e.clientY];moved=0;orbit.drag=true;orbit.idle=0;try{cv.setPointerCapture(e.pointerId)}catch(x){}});
cv.addEventListener('pointermove',function(e){var p=pts[e.pointerId],ids=Object.keys(pts);
  if(!p){showTip(hit(e));return;}var dx=e.clientX-p[0],dy=e.clientY-p[1];moved+=Math.abs(dx)+Math.abs(dy);pts[e.pointerId]=[e.clientX,e.clientY];orbit.idle=0;
  if(ids.length===2){var a=pts[ids[0]],b=pts[ids[1]],d=Math.hypot(a[0]-b[0],a[1]-b[1]);if(pinch)orbit.dist=Math.max(70,Math.min(320,orbit.dist*pinch/d));pinch=d;return;}
  orbit.az-=dx*.006;orbit.el=Math.max(.06,Math.min(1.25,orbit.el+dy*.005));tip.hidden=true;});
function up(e){var was=pts[e.pointerId];delete pts[e.pointerId];pinch=0;orbit.drag=Object.keys(pts).length>0;
  if(was&&moved<6){var h=hit(e);if(h&&S.view==='field'&&S.memes[h.i])pickMeme(h.i);else showTip(h);}}
cv.addEventListener('pointerup',up);cv.addEventListener('pointercancel',up);cv.addEventListener('pointerleave',function(){tip.hidden=true});
cv.addEventListener('wheel',function(e){e.preventDefault();orbit.dist=Math.max(70,Math.min(320,orbit.dist*(e.deltaY>0?1.08:.93)));orbit.idle=0;},{passive:false});

var t0=performance.now();
function frame(t){requestAnimationFrame(frame);var dt=(t-t0)/1000;t0=t;orbit.idle+=dt;
  var sway=reduce||orbit.drag||orbit.idle<4?0:Math.sin(t/5200)*.12,az=orbit.az+sway,ce=Math.cos(orbit.el),portrait=cam.aspect<1,d=orbit.dist*(portrait?1.28:1)*(S.view==='field'?1.15:1);
  cam.position.set(orbit.tx+d*Math.sin(az)*ce,orbit.ty+d*Math.sin(orbit.el),d*Math.cos(az)*ce);cam.lookAt(orbit.tx,orbit.ty,0);
  if(glow.visible&&!reduce)glow.material.opacity=.16+.12*Math.sin(t/260);
  R.render(scene,cam);overlay();}
start();requestAnimationFrame(frame);
})();
</script>
"""
