import json,html,sys
THEME=sys.argv[1] if len(sys.argv)>1 else "a"
ACT={"a":"#FFE14D","b":"#E60012","c":"#FFFFFF"}[THEME]
INA={"a":"#FFFFFF","b":"#111111","c":"#BFBFBF"}[THEME]
SP="./"
SEG=json.load(open(SP+"seg.json")); W=json.load(open(SP+"words.json")); TR=json.load(open(SP+"tracks.json"))
K=1.5; FPS=30000/1001
starts=[];acc=0
for a,b,v in SEG: starts.append(acc); acc+=b-a
ZM=[([1.0,1.07][i%2],921.6) for i in range(len(SEG))]
if THEME=='c': ZM[2]=(1.2,1920.0)
VID=round(acc,3); END=4.6; TOTAL=round(VID+END,2)
def a2o(t):
  for s,(a,b,v) in zip(starts,SEG):
    if a<=t<b: return s+t-a
def v2o(t):
  for s,(a,b,v) in zip(starts,SEG):
    if v<=t<v+(b-a): return s+t-v
FIX={"2":"DUA","1":"SATU","boot":"BONET","spec":"SPEK","colour":"COLOUR"}
# ---- captions
chunks=[];cur=[]
for w in W:
  o=None
  for st,(a,b,v) in zip(starts,SEG):
    if min(w["e"],b)-max(w["s"],a)>0.05: o=st+max(w["s"],a+0.02)-a; break
  if o is None: continue
  raw=w["w"]; core=raw.strip(".,?!"); txt=FIX.get(core.lower(),core).upper()
  if core.lower()=="okey": continue
  e=o+min(0.9,w["e"]-max(w["s"],0))
  cur.append([round(o,3),round(e,3),txt])
  if raw[-1] in ".,?": chunks.append(cur); cur=[]
if cur: chunks.append(cur)
import math
bal=[]
for ph in chunks:
  n=len(ph); k=math.ceil(n/4); sz=[n//k+(1 if i<n%k else 0) for i in range(k)]; p=0
  for z in sz: bal.append(ph[p:p+z]); p+=z
chunks=bal
cap_html=[];tlj=[]
for i,c in enumerate(chunks):
  s=c[0][0]; nxt=chunks[i+1][0][0] if i+1<len(chunks) else VID
  e=min(nxt,c[-1][1]+0.5); 
  if e-s<0.3: e=s+0.3
  cid=f"cap{i}"
  spans="".join(f'<span class="w" id="{cid}w{j}">{html.escape(x[2])}</span> ' for j,x in enumerate(c))
  cap_html.append(f'<div class="cap clip" id="{cid}" data-start="{s:.3f}" data-duration="{e-s:.3f}"><div class="capin">{spans}</div></div>')
  tlj.append(f'tl.fromTo("#{cid} .capin",{{scale:0.82,opacity:0}},{{scale:1,opacity:1,duration:0.12,ease:"back.out(2.5)"}},{s:.3f});')
  for j,x in enumerate(c):
    tlj.append(f'tl.set("#{cid}w{j}",{{color:"{ACT}",scale:1.08}},{x[0]:.3f});')
    if j+1<len(c): tlj.append(f'tl.set("#{cid}w{j}",{{color:"{INA}",scale:1}},{c[j+1][0]:.3f});')
# ---- tracking boxes: name, label, kind, out-time window (via source video time window)
if THEME=="c":
  TR=json.load(open(SP+"tracks_s.json"))
  BOX=[(["xforce"],"ULTIMATE · TULISAN XFORCE","ok",11.0,15.5),
       (["urban_bonet"],"URBAN · TIADA TULISAN","no",19.8,20.9),
       (["spoiler_ult"],"ULTIMATE · SPOILER BELAKANG","ok",30.4,32.6),
       (["urban_h"],"URBAN","urb",44.6,46.15),
       (["ult_h","ult_h2"],"ULTIMATE · SPOILER","ok",46.2,49.42),
       (["ult_k"],"ULTIMATE · SPOILER","ok",52.0,56.55)]
else:
  BOX=[([n],l,k,a,b) for n,l,k,a,b in [("xforce","ULTIMATE · ADA TULISAN XFORCE","ok",11.0,15.5),
     ("urban_bonet","URBAN · KOSONG","no",19.8,21.62),("spoiler_ult","SPOILER BELAKANG · ULTIMATE","ok",30.4,32.93),
     ("urban_h","URBAN","urb",44.6,46.15),("ult_h","ULTIMATE · ADA SPOILER","ok",46.2,49.42),("ult_k","ULTIMATE · SPOILER","ok",52.0,56.55)]]
box_html=[];sfx=[];tag_html=[]
for n,(names,label,kind,t0,t1) in enumerate(BOX):
  pts=[]
  for name in names:
    d=TR[name]; pts+=[(v2o(t),b) for t,b in zip(d["t"],d["b"]) if t0<=t<=t1 and v2o(t) is not None]
  pts.sort(); s=pts[0][0]; e=pts[-1][0]+1/FPS
  bid=f"box{n}"
  tagin="" if THEME=="c" else f'<div class="tag"><span>{html.escape(label)}</span></div>'
  box_html.append(f'<div class="trk clip {kind}" id="{bid}" data-start="{s:.3f}" data-duration="{e-s:.3f}"><div class="frame"><i class="c tl"></i><i class="c tr"></i><i class="c bl"></i><i class="c br"></i><div class="scan"></div></div>{tagin}</div>')
  if THEME=="c":
    tag_html.append(f'<div class="tagx clip {kind}" id="tag{n}" data-start="{s:.3f}" data-duration="{e-s:.3f}"><span>{html.escape(label)}</span></div>')
    TW=len(label)*21.5+48; TH=52
    zoom_at=lambda t:ZM[max(i for i,st in enumerate(starts) if st<=t+1e-6)]
    for t,(x,y,w,h) in pts:
      z,oy=zoom_at(t); X=540+z*(x*K-12-540); Y=oy+z*(y*K-12-oy)
      tx=X; ty=Y-TH-14
      ty=min(max(ty,300),1040-TH)
      xmax=(888 if ty+TH<=840 else 780)-TW
      tx=min(max(tx,124),xmax)
      tlj.append(f'tl.set("#tag{n}",{{x:{tx:.1f},y:{ty:.1f},force3D:true}},{t:.3f});')
  for t,(x,y,w,h) in pts:
    X,Y,Wd,H=x*K,y*K,w*K,h*K; pad=12
    tlj.append(f'tl.set("#{bid}",{{x:{X-pad:.1f},y:{Y-pad:.1f},width:{Wd+2*pad:.1f},height:{H+2*pad:.1f},force3D:true}},{t:.3f});')
  if THEME=="c":
    tlj.append(f'tl.fromTo("#{bid} .frame",{{opacity:0}},{{opacity:1,duration:0.3,ease:"power2.out"}},{s:.3f});')
    tlj.append(f'tl.fromTo("#{bid} .c",{{scale:1.6,opacity:0}},{{scale:1,opacity:1,duration:0.35,ease:"power3.out",stagger:0.04}},{s:.3f});')
    tlj.append(f'tl.fromTo("#tag{n} span",{{yPercent:110}},{{yPercent:0,duration:0.35,ease:"power3.out"}},{s+0.15:.3f});')
    tlj.append(f'tl.fromTo("#tag{n}",{{opacity:0}},{{opacity:1,duration:0.2}},{s+0.15:.3f});')
    tlj.append(f'tl.to("#{bid} .frame, #tag{n}",{{opacity:0,duration:0.22,ease:"power1.in"}},{e-0.24:.3f});')
  else:
    tlj.append(f'tl.fromTo("#{bid} .frame",{{scale:1.35,opacity:0}},{{scale:1,opacity:1,duration:0.25,ease:"power3.out"}},{s:.3f});')
    tlj.append(f'tl.fromTo("#{bid} .tag",{{y:14,opacity:0}},{{y:0,opacity:1,duration:0.2,ease:"power2.out"}},{s+0.12:.3f});')
    tlj.append(f'tl.fromTo("#{bid} .scan",{{y:0}},{{y:"100%",duration:{min(1.2,e-s-0.1):.2f},ease:"none"}},{s:.3f});')
  sfx.append(("pop",s))
# ---- titles / labels
sec=[("lbl1","BEZA #1","TULISAN XFORCE",a2o(10.58),a2o(21.6)),
     ("lbl2","BEZA #2","SPOILER BELAKANG",a2o(22.9),a2o(56.5))]
lbl_html=[]
for i,(lid,k,t,s,e) in enumerate(sec):
  lbl_html.append(f'<div class="lbl clip" id="{lid}" data-start="{s:.3f}" data-duration="{e-s:.3f}"><span class="k">{k}</span><span class="t">{t}</span><span class="n">{i+1}/2</span></div>')
  tlj.append(f'tl.fromTo("#{lid}",{{x:-700}},{{x:0,duration:0.35,ease:"power4.out"}},{s:.3f});')
  sfx.append(("whoosh",max(0,s-0.05)))
same=a2o(57.27)
tlj.append(f'tl.fromTo("#same",{{scale:0.4,opacity:0}},{{scale:1,opacity:1,duration:0.3,ease:"back.out(2)"}},{same:.3f});')
sfx.append(("ding",same))
# zoom punch per segment (jump-cut masking)
for i,s0 in enumerate(starts):
  z,oy=ZM[i]
  tlj.append(f'tl.set("#stage",{{scale:{z},transformOrigin:"50% {oy}px"}},{s0:.3f});')
# hook
tlj.append('tl.fromTo("#hook .l1",{y:-60,opacity:0},{y:0,opacity:1,duration:0.3,ease:"power3.out"},0.05);')
tlj.append('tl.fromTo("#hook .l2",{scale:0.6,opacity:0},{scale:1,opacity:1,duration:0.35,ease:"back.out(2.2)"},0.35);')
tlj.append('tl.to("#hook .l2",{scale:1.05,duration:0.4,yoyo:true,repeat:3,ease:"sine.inOut"},0.8);')
sfx.append(("whoosh",0.0))
# end card
tlj.append(f'tl.fromTo("#end .card",{{y:80,opacity:0}},{{y:0,opacity:1,duration:0.4,ease:"power3.out"}},{VID+0.05:.3f});')
for i in range(3): tlj.append(f'tl.fromTo("#end .row{i}",{{x:-60,opacity:0}},{{x:0,opacity:1,duration:0.25,ease:"power2.out"}},{VID+0.35+i*0.25:.3f});')
tlj.append(f'tl.fromTo("#end .cta",{{scale:0.7,opacity:0}},{{scale:1,opacity:1,duration:0.35,ease:"back.out(2)"}},{VID+1.3:.3f});')
tlj.append(f'tl.to("#end .cta",{{scale:1.05,duration:0.45,yoyo:true,repeat:5,ease:"sine.inOut"}},{VID+1.7:.3f});')
sfx.append(("whoosh",VID)); sfx.append(("ding",VID+1.3))
SFXD={"pop":(0.12,0.45),"whoosh":(0.45,0.35),"ding":(0.5,0.35)}
sfx_html="\n".join(f'<audio id="sfx{i}" class="clip" src="assets/{k}.wav" data-start="{t:.3f}" data-duration="{SFXD[k][0]}" data-volume="{SFXD[k][1]}"></audio>' for i,(k,t) in enumerate(sfx))
HOOK={"a":'<div class="l1">2 XFORCE · WARNA SAMA</div><div class="l2">BOLEH TEKA MANA SATU URBAN?</div>',
 "b":'<div class="l1">KUIZ 3 SAAT</div><div class="l2">MANA SATU <u>URBAN</u>?</div>',
 "c":'<div class="l1">Warna sama. Harga lain.</div><div class="l2">URBAN <i>vs</i> ULTIMATE</div>'}[THEME]
TCSS={"a":"","b":"""
.capin{font:900 60px/1.25 Mont;-webkit-text-stroke:0;text-shadow:none;color:#111;background:#fff;padding:10px 26px;border-radius:18px;box-shadow:0 10px 30px rgba(0,0,0,.4)}
.capin .w{color:#111}
#hook .l1{background:#E60012;color:#fff;font:900 48px Mont;border-radius:40px;padding:12px 34px}
#hook .l2{color:#fff;font:400 128px/1 Anton;-webkit-text-stroke:5px #000}
#hook .l2 u{text-decoration:none;color:#FFE14D}
#hook .opt{margin-top:34px;display:flex;gap:300px;justify-content:center}
#hook .opt span{width:130px;height:130px;border-radius:50%;background:#E60012;border:8px solid #fff;color:#fff;font:400 84px/114px Anton;box-shadow:0 10px 30px rgba(0,0,0,.5)}
.trk .frame{border:6px solid #E60012;border-radius:999px;box-shadow:0 0 0 6px rgba(255,255,255,.85),0 0 30px rgba(230,0,18,.7)}
.trk .c,.trk .scan{display:none}
.trk .tag{background:#E60012;color:#fff;border-radius:40px;padding:10px 22px;font:900 34px Mont}
.trk.urb .frame{border-color:#3BA4FF;box-shadow:0 0 0 6px rgba(255,255,255,.85),0 0 30px rgba(59,164,255,.7)} .trk.urb .tag{background:#3BA4FF}
.trk.no .frame{border-style:dashed}
.lbl{border-radius:50px}.lbl .k{background:#E60012;font-size:44px}.lbl .t{background:#fff}.lbl .n{background:#E60012;color:#fff}
#chip{background:#E60012;border:0}#chip b{color:#fff}
#end .card{background:rgba(230,0,18,.92);border:6px solid #fff}#end h2 em{color:#fff;text-decoration:underline}
#end .ic{background:#fff}
#same em{color:#FFE14D}
""","c":"""
#base{filter:saturate(.85) contrast(1.08) brightness(.97)}
#stage::after{content:"";position:absolute;inset:0;background:radial-gradient(ellipse at 50% 45%,transparent 55%,rgba(0,0,0,.55)),linear-gradient(180deg,rgba(0,0,0,.35) 0,transparent 26%,transparent 50%,rgba(0,0,0,.55) 66%,rgba(0,0,0,.55) 100%);pointer-events:none}
.cap{top:1130px}
.capin{color:#BFBFBF;font:700 58px/1.2 Mont;letter-spacing:2px;-webkit-text-stroke:0;text-shadow:0 2px 12px rgba(0,0,0,.85),0 0 2px #000}
.capin .w{color:#BFBFBF}
#hook{top:300px}
#hook .l1{background:rgba(14,14,16,.7);font:600 44px Mont;letter-spacing:3px;color:#fff;padding:10px 24px;border-radius:2px}
#hook .l2{font:400 120px/1 Anton;color:#fff;-webkit-text-stroke:0;text-shadow:0 6px 30px rgba(0,0,0,.7);letter-spacing:2px}
#hook .l2 i{font-style:normal;color:#fff;font-size:80px;vertical-align:middle}
.trk{will-change:transform}
.trk .frame{border:1.5px solid rgba(255,255,255,.55);border-radius:3px;box-shadow:0 0 0 1px rgba(0,0,0,.25),inset 0 0 0 1px rgba(0,0,0,.15);background:rgba(255,255,255,.04);overflow:visible}
.trk .c{border-color:#fff;border-width:5px;width:30px;height:30px;border-radius:0!important;filter:drop-shadow(0 1px 2px rgba(0,0,0,.6))}
.trk .tl{left:-3px;top:-3px}.trk .tr{right:-3px;top:-3px}.trk .bl{left:-3px;bottom:-3px}.trk .br{right:-3px;bottom:-3px}
.trk .scan{display:none}
.trk .tag{background:none;padding:0;bottom:calc(100% + 16px);left:-3px;overflow:hidden;border-radius:2px;box-shadow:0 8px 24px rgba(0,0,0,.35)}
.trk .tag span{display:block;background:rgba(14,14,16,.86);color:#fff;font:700 30px Mont;letter-spacing:2.5px;padding:11px 20px 11px 16px;border-left:6px solid #E60012}
.trk .tag::after{content:"";position:absolute;left:0;top:100%;width:2px;height:16px;background:rgba(255,255,255,.8)}
.trk.no .tag,.trk.urb .tag{background:rgba(15,15,18,.78);color:#fff}
.trk.no .frame,.trk.urb .frame{border-color:rgba(255,255,255,.7);box-shadow:none}.trk.no .c,.trk.urb .c{border-color:#fff}
.trk.urb .tag span{border-left-color:#3BA4FF}.trk.no .tag span{border-left-color:#9A9A9A}
.lbl{box-shadow:0 8px 24px rgba(0,0,0,.3);border-radius:2px;background:rgba(14,14,16,.82);padding:0 8px 0 18px;margin-left:0}.lbl .k{background:none;font:400 60px Anton;color:#FF6B75;padding-left:0}
.lbl .t{background:none;color:#fff;font:700 40px Mont;letter-spacing:3px;text-shadow:0 2px 10px #000;border-left:2px solid rgba(255,255,255,.6)}
.lbl .n{background:none;color:rgba(255,255,255,.85)}
#chip{background:rgba(14,14,16,.82);border:0;border-radius:0;font:600 28px Mont;letter-spacing:3px;text-shadow:0 2px 8px #000}#chip b{color:#FF8A92}
#same{font-size:96px;-webkit-text-stroke:0;text-shadow:0 6px 30px rgba(0,0,0,.7)}#same em{color:#fff;border-bottom:8px solid #E60012}
#end .card{background:rgba(255,255,255,.94);border:0;border-radius:6px}#end h2{color:#111}#end h2 em{color:#E60012}
#end .row{color:#111}#end .ic{background:#111;color:#fff}#end .row2 .ic{background:#E60012;color:#fff}
#end .cta .q{-webkit-text-stroke:0;text-shadow:0 6px 30px #000}#end .cta .q .u{color:#fff}#end .cta .q .x{color:#FF6B75}
.tagx{position:absolute;left:0;top:0;overflow:hidden;border-radius:2px;box-shadow:0 8px 24px rgba(0,0,0,.35);white-space:nowrap}
.tagx span{display:block;background:rgba(14,14,16,.86);color:#fff;font:700 30px/30px Mont;letter-spacing:2.5px;padding:11px 20px 11px 16px;border-left:6px solid #E60012}
.tagx.urb span{border-left-color:#3BA4FF}.tagx.no span{border-left-color:#9A9A9A}
#hook{left:120px;width:768px;top:420px}
#chip{left:120px;top:296px}
.lbl{left:120px;top:356px}
.cap{left:120px;width:660px;top:1060px;height:186px;align-items:flex-end}
.capin{font-size:54px}
#same{left:120px;width:768px;top:560px;font-size:90px}
#end .card{left:120px;width:768px;top:300px;padding:36px 36px 32px}
#end h2{font-size:62px}#end .row{font-size:38px;margin-top:22px}#end .ic{flex-basis:56px;height:56px;font-size:32px}
#end .cta{left:120px;width:660px;top:850px}
#end .cta .q{font-size:62px}
#end .cta .s{font-size:24px;margin-top:22px;padding:12px 24px}
#end .cta .s .plus{width:36px;height:36px;font-size:30px}
#end .cta .s2{font-size:28px;margin-top:12px}
"""}[THEME]
H=f'''<!doctype html>
<html lang="ms" data-resolution="portrait">
<head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/>
<script src="assets/gsap.min.js"></script>
<style>
@font-face{{font-family:Anton;src:url(assets/anton.woff2) format("woff2");}}
@font-face{{font-family:Mont;src:url(assets/montserrat.woff2) format("woff2");font-weight:100 900;}}
:root{{--y:#FFE14D;--r:#FF3B3B;--g:#2BE38A;--b:#3BA4FF}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1920px;overflow:hidden;background:#000}}
#root{{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:Mont,sans-serif}}
#stage{{position:absolute;left:0;top:0;width:1080px;height:1920px;transform-origin:50% 48%}}
#base{{position:absolute;left:0;top:0;width:1080px;height:1920px;object-fit:cover}}
#endbg{{position:absolute;left:0;top:0;width:1080px;height:1920px}}
.trk{{position:absolute;left:0;top:0;width:100px;height:100px}}
.trk .frame{{position:absolute;inset:0;border:3px solid rgba(255,225,77,.55);border-radius:10px;box-shadow:0 0 22px rgba(255,225,77,.45),inset 0 0 18px rgba(255,225,77,.25);overflow:hidden}}
.trk .c{{position:absolute;width:34px;height:34px;border:7px solid var(--y)}}
.trk .tl{{left:-4px;top:-4px;border-right:0;border-bottom:0;border-radius:10px 0 0 0}}
.trk .tr{{right:-4px;top:-4px;border-left:0;border-bottom:0;border-radius:0 10px 0 0}}
.trk .bl{{left:-4px;bottom:-4px;border-right:0;border-top:0;border-radius:0 0 0 10px}}
.trk .br{{right:-4px;bottom:-4px;border-left:0;border-top:0;border-radius:0 0 10px 0}}
.trk .scan{{position:absolute;left:0;top:-6px;width:100%;height:6px;background:linear-gradient(90deg,transparent,rgba(255,225,77,.9),transparent)}}
.trk .tag{{position:absolute;left:-3px;bottom:calc(100% + 12px);white-space:nowrap;font:800 34px Mont;letter-spacing:.5px;color:#111;background:var(--y);padding:8px 16px;border-radius:8px;box-shadow:0 6px 18px rgba(0,0,0,.45)}}
.trk.no .frame{{border-color:rgba(255,59,59,.6);box-shadow:0 0 22px rgba(255,59,59,.5)}} .trk.no .c{{border-color:var(--r)}} .trk.no .tag{{background:var(--r);color:#fff}} .trk.no .scan{{background:linear-gradient(90deg,transparent,rgba(255,59,59,.9),transparent)}}
.trk.urb .frame{{border-color:rgba(59,164,255,.6);box-shadow:0 0 22px rgba(59,164,255,.5)}} .trk.urb .c{{border-color:var(--b)}} .trk.urb .tag{{background:var(--b);color:#fff}} .trk.urb .scan{{background:linear-gradient(90deg,transparent,rgba(59,164,255,.9),transparent)}}
.cap{{position:absolute;left:70px;width:860px;top:1210px;height:200px;display:flex;align-items:center;justify-content:center;text-align:center}}
.capin{{font:900 76px/1.08 Mont;color:#fff;-webkit-text-stroke:3px #000;paint-order:stroke fill;text-shadow:0 6px 0 rgba(0,0,0,.55),0 0 24px rgba(0,0,0,.5)}}
.capin .w{{display:inline-block}}
#hook{{position:absolute;left:70px;width:860px;top:230px;text-align:center}}
#hook .l1{{font:900 54px Mont;color:#fff;background:rgba(0,0,0,.72);display:inline-block;padding:10px 26px;border-radius:12px;letter-spacing:1px}}
#hook .l2{{margin-top:22px;font:400 112px/1.0 Anton;color:var(--y);-webkit-text-stroke:4px #000;paint-order:stroke fill;text-shadow:0 8px 0 rgba(0,0,0,.6)}}
#chip{{position:absolute;left:70px;top:230px;font:800 30px Mont;color:#fff;background:rgba(0,0,0,.6);padding:8px 18px;border-radius:30px;border:2px solid rgba(255,255,255,.35)}}
#chip b{{color:var(--y)}}
.lbl{{position:absolute;left:70px;top:300px;display:flex;align-items:stretch;border-radius:14px;overflow:hidden;box-shadow:0 10px 30px rgba(0,0,0,.45)}}
.lbl span{{display:flex;align-items:center;padding:14px 22px}}
.lbl .k{{font:400 46px Anton;background:var(--r);color:#fff;letter-spacing:1px}}
.lbl .t{{font:900 42px Mont;background:#fff;color:#111}}
.lbl .n{{font:800 32px Mont;background:#111;color:var(--y)}}
#same{{position:absolute;left:70px;width:860px;top:470px;text-align:center;font:400 104px/1.02 Anton;color:#fff;-webkit-text-stroke:4px #000;paint-order:stroke fill;text-shadow:0 8px 0 rgba(0,0,0,.6)}}
#same em{{font-style:normal;color:var(--g)}}
#end .card{{position:absolute;left:70px;width:860px;top:300px;background:rgba(10,10,12,.82);border:3px solid rgba(255,255,255,.15);border-radius:28px;padding:44px 44px 40px}}
#end h2{{font:400 74px/1.05 Anton;color:#fff;letter-spacing:.5px}} #end h2 em{{font-style:normal;color:var(--y)}}
#end .row{{display:flex;align-items:center;gap:22px;margin-top:30px;font:800 46px Mont;color:#fff}}
#end .ic{{flex:0 0 66px;height:66px;border-radius:50%;display:flex;align-items:center;justify-content:center;font:900 40px Mont;color:#111;background:var(--y)}}
#end .row2 .ic{{background:var(--g)}}
#end .cta{{position:absolute;left:70px;width:860px;top:1010px;text-align:center}}
#end .cta .q{{font:400 84px/1.05 Anton;color:#fff;-webkit-text-stroke:3px #000;paint-order:stroke fill}}
#end .cta .q .u{{color:var(--b)}} #end .cta .q .x{{color:var(--y)}}
#end .cta .s{{margin-top:26px;display:inline-block;white-space:nowrap;font:800 34px Mont;color:#111;background:#fff;padding:14px 30px;border-radius:40px}}
#end .cta .s .plus{{display:inline-flex;width:46px;height:46px;border-radius:50%;background:#FE2C55;color:#fff;align-items:center;justify-content:center;font:900 40px Mont;margin-right:12px;vertical-align:middle}}
#end .cta .s b{{color:#FE2C55}}
#end .cta .s2{{margin-top:16px;font:700 34px Mont;color:#fff;text-shadow:0 2px 8px #000}}
#guides{{position:absolute;inset:0;pointer-events:none;display:none}}
{TCSS}
</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920">
  <img id="endbg" class="clip" src="assets/endbg.jpg" data-start="{VID-0.05:.3f}" data-duration="{END+0.05:.2f}"/>
  <div id="stage">
    <video id="base" class="clip" src="assets/base.mp4" data-start="0" data-duration="{VID}" data-has-audio="true" playsinline></video>
    {"".join(box_html)}
  </div>
  <div id="hook" class="clip" data-start="0" data-duration="3.4">{HOOK}</div>
  <div id="chip" class="clip" data-start="3.4" data-duration="{VID-3.4:.3f}"><b>EP 1</b> · Faridah Mitsubishi Perak</div>
  {"".join(tag_html)}
  {"".join(lbl_html)}
  <div id="same" class="clip" data-start="{same:.3f}" data-duration="{VID-same:.3f}">YANG LAIN?<br/><em>SEMUA SAMA!</em></div>
  {"".join(cap_html)}
  <div id="end" class="clip" data-start="{VID:.3f}" data-duration="{END}">
    <div class="card"><h2>BEZA LUARAN <em>URBAN vs ULTIMATE</em> CUMA 2:</h2>
      <div class="row row0"><span class="ic">1</span>Tulisan XFORCE di bonet</div>
      <div class="row row1"><span class="ic">2</span>Spoiler belakang</div>
      <div class="row row2"><span class="ic">✔</span>Bentuk, lampu, rupa: sama</div></div>
    <div class="cta"><div class="q">KOMEN: <span class="u">URBAN</span> ATAU <span class="x">ULTIMATE</span>?</div><div class="s"><span class="plus">+</span> FOLLOW <b>Faridah Mitsubishi Perak</b></div><div class="s2">untuk episod seterusnya</div></div>
  </div>
  {sfx_html}
</div>
<script>
const tl=gsap.timeline({{paused:true}});
{chr(10).join(tlj)}
window.__timelines=window.__timelines||{{}};
window.__timelines["main"]=tl;
tl.seek(0);
</script>
</body></html>'''
open(SP+f"hf/ep1{'' if THEME=='a' else '_'+THEME}/index.html","w").write(H)
print("VID",VID,"TOTAL",TOTAL,"chunks",len(chunks),"lines",len(tlj))
for c in chunks: print(c[0][0], " ".join(x[2] for x in c))
