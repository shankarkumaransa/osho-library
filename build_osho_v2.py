#!/usr/bin/env python3
"""
Osho Library Index Builder v2
Produces a compressed HTML under 25MB for GitHub Pages.
Usage: python3 build_osho_v2.py
"""

import os, json, zlib, base64, re
from html.parser import HTMLParser

BOOKS_PATH  = "/Users/prarabdha/Books/Osho/World/Books"
OUTPUT_FILE = os.path.expanduser("~/Downloads/OshoLibrary_Online.html")

class TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.skip  = False

    def handle_starttag(self, tag, attrs):
        if tag in ("script","style"): self.skip = True
        if tag in ("p","br","div","h1","h2","h3","h4","tr","li"):
            self.parts.append(" ")

    def handle_endtag(self, tag):
        if tag in ("script","style"): self.skip = False

    def handle_data(self, data):
        if not self.skip:
            s = data.strip()
            if s: self.parts.append(s)

    def get_text(self):
        txt = " ".join(self.parts)
        txt = re.sub(r'\s+', ' ', txt).strip()
        return txt

def extract_text(filepath):
    try:
        with open(filepath,"r",encoding="utf-8",errors="ignore") as f:
            raw = f.read()
        p = TextExtractor()
        p.feed(raw)
        return p.get_text()
    except:
        return ""

def clean_name(f):
    p = f.split("-_-")
    if len(p) >= 2:
        yr = p[0].split("-")[0]
        ti = p[1].replace("_-__"," - ").replace("_-_"," - ").replace("_"," ").strip()
        return f"{ti} ({yr})"
    m = re.match(r'^(\d{4})-\d{2}(?:-\d{2})?[_-]+(.+)$', f)
    if m:
        return m.group(2).replace("_"," ").replace("-"," ").strip() + f" ({m.group(1)})"
    return f.replace("_"," ")

def build():
    print("="*55)
    print("  Osho Library Builder v2 — Optimized Compression")
    print("="*55)

    folders = sorted([
        d for d in os.listdir(BOOKS_PATH)
        if os.path.isdir(os.path.join(BOOKS_PATH,d))
        and not d.startswith(("$","#","."))
    ])
    total = len(folders)
    print(f"  Found {total} books. Indexing...\n")

    books = []
    for i, folder in enumerate(folders):
        fpath = os.path.join(BOOKS_PATH, folder)
        name  = clean_name(folder)

        texts = []
        for root, dirs, files in os.walk(fpath):
            dirs.sort()
            for fname in sorted(files):
                if fname.lower().endswith((".htm",".html")):
                    t = extract_text(os.path.join(root, fname))
                    if t: texts.append(t)

        combined = " ".join(texts).strip()
        # Trim to max 8000 chars per book to keep size down
        if len(combined) > 8000:
            combined = combined[:8000]

        if combined:
            books.append({"i": folder, "n": name, "t": combined})

        pct = int((i+1)/total*100)
        bar = "█"*(pct//5) + "░"*(20-pct//5)
        print(f"  [{bar}] {pct}%  {name[:40]}", end="\r")

    print(f"\n\n  Indexed {len(books)} books. Compressing...")

    raw   = json.dumps(books, ensure_ascii=False, separators=(',',':')).encode('utf-8')
    comp  = zlib.compress(raw, level=9)
    b64   = base64.b64encode(comp).decode('ascii')

    size_mb = len(b64)/1024/1024
    print(f"  Compressed index: {size_mb:.1f} MB")

    html = build_html(b64, len(books))
    with open(OUTPUT_FILE,"w",encoding="utf-8") as f:
        f.write(html)

    out_mb = os.path.getsize(OUTPUT_FILE)/1024/1024
    print(f"  Output file: {out_mb:.1f} MB")
    print(f"  Saved: {OUTPUT_FILE}")
    print("\n  Done! Ready to upload to GitHub Pages.")
    print("="*55)

def build_html(b64, count):
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>Osho Library — Complete Works</title>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,300;0,400;0,600;1,300;1,400&family=Cinzel:wght@400;600&family=EB+Garamond:ital,wght@0,400;1,400&display=swap" rel="stylesheet">
<style>
:root{{--bg:#0c0905;--surface:#131008;--card:#1a1309;--card-hover:#221a0d;--border:#352710;--bl:#4a3818;--gold:#c8a050;--gb:#e0b860;--gd:#7a5e28;--text:#e5d4b0;--td:#8a7050;--tf:#4a3820;--mb:rgba(200,160,80,0.22);--mc:rgba(200,160,80,0.55)}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{background:var(--bg);color:var(--text);font-family:'EB Garamond',Georgia,serif;font-size:18px;line-height:1.75;min-height:100vh}}
.hdr{{text-align:center;padding:60px 24px 44px;border-bottom:1px solid var(--border);position:relative}}
.hdr-eye{{font-family:'Cinzel',serif;font-size:9px;letter-spacing:8px;color:var(--gd);text-transform:uppercase;margin-bottom:20px}}
.hdr h1{{font-family:'Cormorant Garamond',serif;font-weight:300;font-size:clamp(2.6rem,7vw,5rem);color:var(--gold);letter-spacing:3px;line-height:1.05}}
.hdr h1 em{{font-style:italic;color:var(--text);font-weight:300}}
.hdr-sub{{font-family:'EB Garamond',serif;font-style:italic;font-size:1.05rem;color:var(--td);margin-top:12px}}
.hdr-line{{position:absolute;bottom:-1px;left:50%;transform:translateX(-50%);width:160px;height:2px;background:linear-gradient(90deg,transparent,var(--gold),transparent)}}
#loading{{display:flex;flex-direction:column;align-items:center;justify-content:center;min-height:70vh;padding:40px 24px}}
.lcard{{background:var(--card);border:1px solid var(--border);max-width:460px;width:100%;padding:48px;text-align:center;position:relative}}
.lcard::before{{content:'';position:absolute;top:0;left:0;right:0;height:2px;background:linear-gradient(90deg,transparent,var(--gold),transparent)}}
.lcard h2{{font-family:'Cormorant Garamond',serif;font-weight:400;font-size:1.8rem;color:var(--gold);margin-bottom:10px}}
.lcard p{{color:var(--td);font-style:italic;font-size:0.95rem;margin-bottom:24px}}
.ltrack{{height:2px;background:var(--border);margin-bottom:10px;overflow:hidden}}
.lfill{{height:100%;background:linear-gradient(90deg,var(--gd),var(--gb));width:0%;transition:width 0.4s}}
.lpct{{font-family:'Cinzel',serif;font-size:0.7rem;letter-spacing:3px;color:var(--gd)}}
#sa{{display:none}}
.sc{{max-width:720px;margin:0 auto;padding:48px 24px 28px}}
.sw{{display:flex;align-items:center;background:var(--card);border:1px solid var(--border);transition:border-color 0.3s}}
.sw:focus-within{{border-color:var(--gd)}}
.si{{padding:0 22px;color:var(--gd);font-size:1.1rem;flex-shrink:0}}
#q{{flex:1;background:transparent;border:none;outline:none;color:var(--text);font-family:'EB Garamond',serif;font-size:1.4rem;padding:22px 0;caret-color:var(--gold)}}
#q::placeholder{{color:var(--tf);font-style:italic}}
.spin{{width:18px;height:18px;border:2px solid var(--border);border-top-color:var(--gold);border-radius:50%;animation:spin .7s linear infinite;margin-right:20px;display:none;flex-shrink:0}}
@keyframes spin{{to{{transform:rotate(360deg)}}}}
.smeta{{display:flex;justify-content:space-between;align-items:center;margin-top:14px;padding:0 4px}}
.chips{{display:flex;gap:8px;flex-wrap:wrap}}
.chip{{font-size:.78rem;padding:3px 12px;border:1px solid var(--border);color:var(--tf);cursor:pointer;font-family:'EB Garamond',serif;font-style:italic;transition:all .2s}}
.chip:hover{{border-color:var(--gd);color:var(--gd)}}
.bcnt{{font-family:'Cinzel',serif;font-size:.68rem;letter-spacing:3px;color:var(--gd)}}
#ra{{max-width:900px;margin:0 auto;padding:8px 24px 80px}}
.rl{{font-family:'Cinzel',serif;font-size:.68rem;letter-spacing:5px;color:var(--gd);text-transform:uppercase;padding-bottom:16px;border-bottom:1px solid var(--border);margin-bottom:24px}}
.rc{{background:var(--card);border:1px solid var(--border);padding:26px 30px;margin-bottom:12px;cursor:pointer;transition:all .22s;position:relative;overflow:hidden}}
.rcb{{position:absolute;left:0;top:0;bottom:0;width:3px;background:linear-gradient(180deg,var(--gd),var(--gold));transform:scaleY(0);transform-origin:bottom;transition:transform .22s}}
.rc:hover{{border-color:var(--bl);background:var(--card-hover);transform:translateX(3px)}}
.rc:hover .rcb{{transform:scaleY(1)}}
.rn{{font-family:'Cormorant Garamond',serif;font-size:1.2rem;font-weight:600;color:var(--gold);margin-bottom:8px}}
.rs{{font-size:.92rem;color:var(--td);line-height:1.65}}
.rs mark{{background:var(--mb);color:var(--gb);padding:0 2px;font-weight:600;border-radius:2px}}
.rh{{margin-top:10px;font-family:'Cinzel',serif;font-size:.65rem;letter-spacing:3px;color:var(--tf);text-transform:uppercase;opacity:0;transition:opacity .2s}}
.rc:hover .rh{{opacity:1}}
.empty{{text-align:center;padding:70px 20px;color:var(--td)}}
.eo{{font-size:2rem;color:var(--tf);display:block;margin-bottom:16px}}
#reader{{display:none;position:fixed;inset:0;background:var(--bg);z-index:200;flex-direction:column}}
#reader.open{{display:flex}}
.rtop{{display:flex;align-items:center;gap:16px;padding:14px 28px;border-bottom:1px solid var(--border);background:var(--surface);flex-shrink:0}}
.bb{{background:none;border:1px solid var(--border);color:var(--td);font-family:'Cinzel',serif;font-size:.65rem;letter-spacing:3px;padding:8px 16px;cursor:pointer;text-transform:uppercase;transition:all .2s;flex-shrink:0}}
.bb:hover{{border-color:var(--gd);color:var(--gold)}}
#rbt{{flex:1;font-family:'Cormorant Garamond',serif;font-size:1.15rem;color:var(--gold);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
.rfw{{display:flex;align-items:center;gap:6px;flex-shrink:0}}
#rf{{background:var(--card);border:1px solid var(--border);color:var(--text);font-family:'EB Garamond',serif;font-size:1rem;padding:7px 14px;outline:none;width:200px}}
#rf:focus{{border-color:var(--gd)}}
.nb{{background:none;border:1px solid var(--border);color:var(--td);padding:6px 11px;cursor:pointer;font-size:.9rem;transition:all .2s}}
.nb:hover{{border-color:var(--gd);color:var(--gold)}}
#mi{{font-size:.78rem;color:var(--tf);min-width:55px;text-align:center;font-family:'Cinzel',serif}}
#rs{{flex:1;overflow-y:auto;padding:60px max(28px,calc(50vw - 400px))}}
#rt{{font-family:'EB Garamond',serif;font-size:1.18rem;line-height:1.95;color:var(--text);white-space:pre-wrap;word-wrap:break-word}}
#rt mark{{background:var(--mb);color:var(--gb);border-radius:2px;padding:0 2px}}
#rt mark.cur{{background:var(--mc);color:#fff}}
::-webkit-scrollbar{{width:5px}}
::-webkit-scrollbar-track{{background:transparent}}
::-webkit-scrollbar-thumb{{background:var(--border);border-radius:3px}}
::-webkit-scrollbar-thumb:hover{{background:var(--gd)}}
</style>
</head>
<body>
<div class="hdr">
  <div class="hdr-eye">✦  Complete Works  ✦</div>
  <h1>Osho <em>Library</em></h1>
  <div class="hdr-sub">Search across {count} books — one word, infinite wisdom</div>
  <div class="hdr-line"></div>
</div>
<div id="loading">
  <div class="lcard">
    <h2>Loading Library</h2>
    <p>Preparing {count} books…</p>
    <div class="ltrack"><div class="lfill" id="lf"></div></div>
    <div class="lpct" id="lp">0%</div>
  </div>
</div>
<div id="sa">
  <div class="sc">
    <div class="sw">
      <span class="si">◎</span>
      <input type="text" id="q" placeholder="Search any word or phrase…" autocomplete="off" spellcheck="false">
      <div class="spin" id="sp"></div>
    </div>
    <div class="smeta">
      <div class="chips" id="chips"></div>
      <div class="bcnt" id="bc"></div>
    </div>
  </div>
</div>
<div id="ra"></div>
<div id="reader">
  <div class="rtop">
    <button class="bb" onclick="closeReader()">← Back</button>
    <div id="rbt"></div>
    <div class="rfw">
      <input type="text" id="rf" placeholder="Find in book…">
      <button class="nb" onclick="navMark(-1)">↑</button>
      <button class="nb" onclick="navMark(1)">↓</button>
      <span id="mi">—</span>
    </div>
  </div>
  <div id="rs"><div id="rt"></div></div>
</div>
<script id="bd" type="application/octet-stream">{b64}</script>
<script>
var bIdx={{}},bList=[],marks=[],mIdx=0,sTimer=null,origTxt='';
var HINTS=['love','silence','meditation','awareness','death','joy','ego','mind','truth','god','freedom','enlightenment'];

async function loadIndex(){{
  var b64=document.getElementById('bd').textContent.trim();
  var bin=atob(b64),bytes=new Uint8Array(bin.length);
  for(var i=0;i<bin.length;i++)bytes[i]=bin.charCodeAt(i);
  var ds=new DecompressionStream('deflate');
  var w=ds.writable.getWriter();w.write(bytes);w.close();
  var r=ds.readable.getReader(),chunks=[];
  while(true){{var x=await r.read();if(x.done)break;chunks.push(x.value);}}
  var tot=chunks.reduce(function(s,c){{return s+c.length;}},0);
  var out=new Uint8Array(tot),pos=0;
  chunks.forEach(function(c){{out.set(c,pos);pos+=c.length;}});
  g('lf').style.width='80%';g('lp').textContent='80%';await tick();
  var data=JSON.parse(new TextDecoder().decode(out));
  bList=data;bIdx={{}};
  data.forEach(function(b){{bIdx[b.i]=b;}});
  g('lf').style.width='100%';g('lp').textContent='100%';await tick();
  g('bc').textContent=bList.length+' BOOKS';
  buildChips();
  g('loading').style.display='none';g('sa').style.display='block';g('q').focus();
}}

function tick(){{return new Promise(function(r){{setTimeout(r,20);}});}}

function buildChips(){{
  var p=HINTS.slice().sort(function(){{return .5-Math.random();}}).slice(0,6);
  g('chips').innerHTML=p.map(function(w){{return '<span class="chip" onclick="sq(\\''+w+'\\')" >'+w+'</span>';}}).join('');
}}
function sq(w){{g('q').value=w;doSearch(w);}}

document.addEventListener('DOMContentLoaded',function(){{
  loadIndex();
  g('q').addEventListener('input',function(e){{
    clearTimeout(sTimer);var q=e.target.value.trim();
    if(!q){{g('ra').innerHTML='';return;}}
    g('sp').style.display='block';
    sTimer=setTimeout(function(){{doSearch(q);}},350);
  }});
  g('rf').addEventListener('input',function(e){{applyHL(e.target.value.trim());}});
}});

function doSearch(q){{
  g('sp').style.display='none';
  if(!q||!bList.length)return;
  var ws=q.toLowerCase().split(/\s+/).filter(Boolean),res=[];
  for(var i=0;i<bList.length;i++){{
    var b=bList[i],tl=b.t.toLowerCase(),ok=true;
    for(var j=0;j<ws.length;j++){{if(tl.indexOf(ws[j])===-1){{ok=false;break;}}}}
    if(ok)res.push({{id:b.i,name:b.n,snip:snip(b.t,ws[0],220)}});
  }}
  render(res,q,ws);
}}

function snip(t,w,len){{
  var lo=t.toLowerCase(),idx=lo.indexOf(w.toLowerCase());
  if(idx===-1)return t.slice(0,len)+'…';
  var s=Math.max(0,idx-80);
  return(s>0?'…':'')+t.slice(s,Math.min(t.length,idx+len))+'…';
}}

function render(res,q,ws){{
  if(!res.length){{g('ra').innerHTML='<div class="empty"><span class="eo">✦</span>No results for <em>"'+esc(q)+'"</em></div>';return;}}
  var h='<div class="rl">'+res.length+' book'+(res.length>1?'s':'')+' contain &ldquo;'+esc(q)+'&rdquo;</div>';
  for(var i=0;i<res.length;i++){{
    var r=res[i];
    h+='<div class="rc" onclick="openBook(\\''+r.id.replace(/\\\\/g,'\\\\\\\\').replace(/'/g,"\\\\'")+'\\',' +'\\'' +q.replace(/'/g,"\\\\'")+'\\')">'
      +'<div class="rcb"></div><div class="rn">'+esc(r.name)+'</div>'
      +'<div class="rs">'+hlW(r.snip,ws)+'</div>'
      +'<div class="rh">Open book →</div></div>';
  }}
  g('ra').innerHTML=h;
}}

function openBook(id,q){{
  var b=bIdx[id];if(!b){{alert('Book not found.');return;}}
  document.getElementById('reader').classList.add('open');
  document.body.style.overflow='hidden';
  g('rbt').textContent=b.n;origTxt=b.t;
  g('rt').textContent=b.t;g('rs').scrollTop=0;
  if(q){{g('rf').value=q;applyHL(q);}}
  else{{marks=[];g('mi').textContent='—';}}
}}

function closeReader(){{
  document.getElementById('reader').classList.remove('open');
  document.body.style.overflow='';
  g('rf').value='';marks=[];mIdx=0;g('mi').textContent='—';
}}

function applyHL(term){{
  var el=g('rt');
  if(!term){{el.textContent=origTxt;marks=[];g('mi').textContent='—';return;}}
  var re=new RegExp('('+escRe(esc(term))+')','gi');
  el.innerHTML=esc(origTxt).replace(re,'<mark>$1</mark>');
  marks=Array.from(el.querySelectorAll('mark'));mIdx=0;
  if(marks.length){{setCur(0);g('mi').textContent='1/'+marks.length;}}
  else g('mi').textContent='none';
}}

function navMark(d){{
  if(!marks.length)return;
  mIdx=(mIdx+d+marks.length)%marks.length;
  setCur(mIdx);g('mi').textContent=(mIdx+1)+'/'+marks.length;
}}

function setCur(i){{
  marks.forEach(function(m){{m.classList.remove('cur');}});
  if(marks[i]){{marks[i].classList.add('cur');marks[i].scrollIntoView({{behavior:'smooth',block:'center'}});}}
}}

function hlW(t,ws){{
  var r=esc(t);
  ws.forEach(function(w){{r=r.replace(new RegExp('('+escRe(esc(w))+')','gi'),'<mark>$1</mark>');}});
  return r;
}}

function g(id){{return document.getElementById(id);}}
function esc(s){{return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');}}
function escRe(s){{return s.replace(/[.*+?^${{}}()|[\\]\\\\]/g,'\\\\$&');}}
</script>
</body>
</html>'''

if __name__ == "__main__":
    build()
