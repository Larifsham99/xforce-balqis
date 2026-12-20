import json,html,math
SP="/tmp/claude-0/s/348283899865/scratchpad/komp/"
OUT="/tmp/claude-0/s/348283899865/scratchpad/hf/komp/index.html"
ACT,INA="#FFFFFF","#BFBFBF"
C=json.load(open(SP+"clips.json")); SEG=json.load(open(SP+"seg.json")); W=json.load(open(SP+"words.json"))
TR=json.load(open(SP+"tracks_s.json"))
K=1.5; FPS=30000/1001
starts=[];acc=0
for a,b,v in SEG: starts.append(acc); acc+=b-a
CH=[c[3] for c in C]; FA=[c[4] for c in C]
FA[5]="spoiler"; FA[0]=FA[1]="intro"
ZM=[([1.0,1.07][i%2],921.6) for i in range(len(SEG))]
ZM[2]=(1.2,1920.0); ZM[3]=(1.0,921.6); ZM[5]=(1.0,921.6)
VID=round(acc,3); END=6.0; TOTAL=round(VID+END,2)
def v2o(t):
  for s,(a,b,v) in zip(starts,SEG):
    if v<=t<v+(b-a): return s+t-v
FIX={"2":"DUA","1":"SATU","12":"12","8":"8"}
def zoom_at(t): return ZM[max(i for i,st in enumerate(starts) if st<=t+1e-6)]
tlj=[];sfx=[]
# ---------- captions
chunks=[];cur=[]
for w in W:
  o=None
  for st,(a,b,v) in zip(starts,SEG):
    if min(w["e"],b)-max(w["s"],a)>0.05: o=st+max(w["s"],a+0.02)-a; seg_end=st+b-a; break
  if o is None: continue
  raw=w["w"]; core=raw.strip(".,?!"); txt=FIX.get(core.lower(),core).upper()
  if core.lower() in("okey","okay","haa"): continue
  if txt=="12" : txt="12.3"
  if txt==".3": continue
  if txt=="YOUR": txt="YAW"
  if txt=="ES": txt="X"
  e=min(o+min(0.9,w["e"]-w["s"]),seg_end)
  if cur and o-cur[-1][1]>0.6: chunks.append(cur); cur=[]
  cur.append([round(o,3),round(e,3),txt])
  if raw[-1] in ".,?": chunks.append(cur); cur=[]
if cur: chunks.append(cur)
bal=[]
for ph in chunks:
  n=len(ph); k=math.ceil(n/4); sz=[n//k+(1 if i<n%k else 0) for i in range(k)]; p=0
  for z in sz: bal.append(ph[p:p+z]); p+=z
chunks=bal
cap_html=[]
for i,c in enumerate(chunks):
  s=c[0][0]; nxt=chunks[i+1][0][0] if i+1<len(chunks) else VID
  e=min(nxt,c[-1][1]+0.5)
  if e-s<0.3: e=s+0.3
  cid=f"cap{i}"
  spans="".join(f'<span class="w" id="{cid}w{j}">{html.escape(x[2])}</span> ' for j,x in enumerate(c))
  cap_html.append(f'<div class="cap clip" id="{cid}" data-start="{s:.3f}" data-duration="{e-s:.3f}"><div class="capin">{spans}</div></div>')
  tlj.append(f'tl.fromTo("#{cid} .capin",{{scale:0.86,opacity:0}},{{scale:1,opacity:1,duration:0.12,ease:"back.out(2.2)"}},{s:.3f});')
  for j,x in enumerate(c):
    tlj.append(f'tl.set("#{cid}w{j}",{{color:"{ACT}"}},{x[0]:.3f});')
    if j+1<len(c): tlj.append(f'tl.set("#{cid}w{j}",{{color:"{INA}"}},{c[j+1][0]:.3f});')
# ---------- tracking boxes (exterior, reuse EP1 rigid tracks)
BOX=[(["xforce"],"ULTIMATE · TULISAN XFORCE","ok",11.0,15.5),
     (["urban_bonet"],"URBAN · TIADA TULISAN","no",19.8,20.9),
     (["spoiler_ult"],"ULTIMATE · SPOILER BELAKANG","ok",30.4,32.6)]
box_html=[];tag_html=[]
for n,(names,label,kind,t0,t1) in enumerate(BOX):
  pts=[]
  for name in names:
    d=TR[name]; pts+=[(v2o(t),b) for t,b in zip(d["t"],d["b"]) if t0<=t<=t1 and v2o(t) is not None]
  pts.sort(); s=pts[0][0]; e=pts[-1][0]+1/FPS
  bid=f"box{n}"
  box_html.append(f'<div class="trk clip {kind}" id="{bid}" data-start="{s:.3f}" data-duration="{e-s:.3f}"><div class="frame"><i class="c tl"></i><i class="c tr"></i><i class="c bl"></i><i class="c br"></i></div></div>')
  tag_html.append(f'<div class="tagx clip {kind}" id="tag{n}" data-start="{s:.3f}" data-duration="{e-s:.3f}"><span>{html.escape(label)}</span></div>')
  TW=len(label)*21.5+48; TH=52
  for t,(x,y,w,h) in pts:
    z,oy=zoom_at(t); X=540+z*(x*K-12-540); Y=oy+z*(y*K-12-oy)
    ty=min(max(Y-TH-14,300),1040-TH); xmax=(888 if ty+TH<=840 else 780)-TW; tx=min(max(X,124),xmax)
    tlj.append(f'tl.set("#tag{n}",{{x:{tx:.1f},y:{ty:.1f},force3D:true}},{t:.3f});')
    Xb,Yb,Wd,H=x*K,y*K,w*K,h*K; pad=12
    tlj.append(f'tl.set("#{bid}",{{x:{Xb-pad:.1f},y:{Yb-pad:.1f},width:{Wd+2*pad:.1f},height:{H+2*pad:.1f},force3D:true}},{t:.3f});')
  tlj.append(f'tl.fromTo("#{bid} .frame",{{opacity:0}},{{opacity:1,duration:0.3,ease:"power2.out"}},{s:.3f});')
  tlj.append(f'tl.fromTo("#{bid} .c",{{scale:1.6,opacity:0}},{{scale:1,opacity:1,duration:0.35,ease:"power3.out",stagger:0.04}},{s:.3f});')
  tlj.append(f'tl.fromTo("#tag{n} span",{{yPercent:110}},{{yPercent:0,duration:0.35,ease:"power3.out"}},{s+0.15:.3f});')
  tlj.append(f'tl.fromTo("#tag{n}",{{opacity:0}},{{opacity:1,duration:0.2}},{s+0.15:.3f});')
  tlj.append(f'tl.to("#{bid} .frame, #tag{n}",{{opacity:0,duration:0.22,ease:"power1.in"}},{e-0.24:.3f});')
  sfx.append(("pop",s))
# ---------- chapters
CHN={"luar":("01","LUARAN"),"seat":("02","TEMPAT DUDUK"),"meter":("03","METER & SKRIN"),"ciri":("04","CIRI PINTAR"),
     "audio":("05","AUDIO"),"selesa":("06","KESELESAAN"),"kabin":("07","KABIN"),"stereng":("08","STERENG"),"rumusan":("✓","RUMUSAN")}
def spans(key,arr):
  out=[];i=0
  while i<len(arr):
    j=i
    while j+1<len(arr) and arr[j+1]==arr[i]: j+=1
    out.append((arr[i],starts[i],starts[j]+SEG[j][1]-SEG[j][0])); i=j+1
  return out
lbl_html=[]
for n,(ch,s,e) in enumerate(spans("ch",CH)):
  if ch not in CHN: continue
  k,t=CHN[ch]; lid=f"lbl{n}"
  cnt='' if ch=="rumusan" else '<span class="n">/08</span>'
  lbl_html.append(f'<div class="lbl clip" id="{lid}" data-start="{s:.3f}" data-duration="{e-s:.3f}"><span class="k">{k}</span>{cnt}<span class="t">{t}</span></div>')
  tlj.append(f'tl.fromTo("#{lid}",{{x:24,opacity:0}},{{x:0,opacity:1,duration:0.35,ease:"power3.out"}},{s:.3f});')
  tlj.append(f'tl.to("#{lid}",{{opacity:0,duration:0.2}},{e-0.22:.3f});')
  sfx.append(("whoosh",max(0,s-0.05)))
# ---------- fact cards: key -> (title, urban, ultimate, same?)
Y,N="✔","✖"
FACT={"intro":("2 VARIAN · WARNA SAMA","Spek asas","High spec",None),
 "xforce":("TULISAN XFORCE DEPAN",N+" Kosong",Y+" Ada",False),
 "bodykit":("BODY KIT & SPOILER",N+" Tiada (boleh tambah)",Y+" Ada",False),
 "seat1":("SEAT KULIT · BUCKET",Y+" Ada",Y+" Ada",True),
 "seat2":("WARNA SEAT","Full black","2 tone",False),
 "meter":("METER","Semi digital (jarum analog)","Fully digital",False),
 "skrin":("SKRIN INFOTAINMENT","8 inci","12.3 inci",False),
 "tpms":("TPMS · TEKANAN TAYAR",N+" Tiada",Y+" Ada",False),
 "avionik":("TILT ANGLE · ARAH · LOKASI",Y+" Ada",Y+" Ada",True),
 "ayc":("AYC · ACTIVE YAW CONTROL",Y+" Ada",Y+" Ada",True),
 "drive":("DRIVE MODE",N+" Tiada",Y+" Ada",False),
 "batt":("PAPARAN BATERI VOLTAGE",Y+" Ada",Y+" Ada",True),
 "wall":("TUKAR WALLPAPER",Y+" Boleh",Y+" Boleh",True),
 "speaker":("SPEAKER","Standard · masih sedap","Yamaha",False),
 "aircon":("AIRCOND · NANOE X","Aircond sama · "+N+" nanoe X",Y+" nanoe X",False),
 "gear":("GEARBOX · E-PARKING AUTO HOLD",Y+" Sama",Y+" Sama",True),
 "chiller":("CHILLER BOX",Y+" Ada",Y+" Ada",True),
 "dashcam":("DASH CAM","Depan sahaja","Depan + belakang",False),
 "lampu":("LAMPU KABIN",Y+" Sama",Y+" Sama",True),
 "dashboard":("DASHBOARD","Kulit hitam","Melange",False),
 "seatbelt":("AMARAN TALI PINGGANG",Y+" Ada",Y+" Ada",True),
 "cruise":("CRUISE CONTROL","Auto cruise","Adaptive cruise",False),
 "tele":("STERENG TELESCOPIC",Y+" Ada",Y+" Ada",True)}
def ic(v):
  if v.startswith(Y): return f'<b class="y">{Y}</b>{html.escape(v[1:].strip())}'
  if v.startswith(N): return f'<b class="x">{N}</b>{html.escape(v[1:].strip())}'
  return html.escape(v)
card_html=[];num=0
nfact=sum(1 for f,_,_ in spans("f",FA) if f in FACT and f!="intro")
for n,(f,s,e) in enumerate(spans("f",FA)):
  if f not in FACT: continue
  t,u,ul,same=FACT[f]; cid=f"fc{n}"
  if f=="intro": s=max(s,4.0); badge=""
  else:
    num+=1; badge=f'<span class="bd {"s" if same else "d"}">{"SAMA" if same else "BEZA"}</span>'
  cnum='' if f=="intro" else f'<span class="no">{num:02d}/{nfact}</span>'
  card_html.append(f'<div class="fc clip" id="{cid}" data-start="{s:.3f}" data-duration="{e-s:.3f}"><div class="hd">{cnum}<span class="ti">{html.escape(t)}</span>{badge}</div>'
    f'<div class="cols"><div class="col u"><i>URBAN</i><p>{ic(u)}</p></div><div class="col m"><i>ULTIMATE</i><p>{ic(ul)}</p></div></div></div>')
  tlj.append(f'tl.fromTo("#{cid}",{{y:-18,opacity:0}},{{y:0,opacity:1,duration:0.3,ease:"power3.out"}},{s+0.05:.3f});')
  tlj.append(f'tl.fromTo("#{cid} .col",{{opacity:0,y:10}},{{opacity:1,y:0,duration:0.25,stagger:0.12,ease:"power2.out"}},{s+0.2:.3f});')
  if badge: tlj.append(f'tl.fromTo("#{cid} .bd",{{scale:0.4,opacity:0}},{{scale:1,opacity:1,duration:0.3,ease:"back.out(2.4)"}},{s+0.45:.3f});')
  tlj.append(f'tl.to("#{cid}",{{opacity:0,duration:0.18}},{e-0.2:.3f});')
  sfx.append(("pop",s+0.45))
# ---------- rumusan card
rs=[s for ch,s,e in spans("ch",CH) if ch=="rumusan"][0]
rows=["Nak simple &amp; jimat","Tak perlu speaker Yamaha","Tak perlu drive mode","Dash cam masih ada"]
rum='<div class="fc clip rum" id="rum" data-start="%.3f" data-duration="%.3f"><div class="hd"><span class="ti">PILIH URBAN JIKA…</span></div>%s</div>'%(rs,VID-rs,"".join(f'<div class="rr" id="rr{i}"><b class="y">{Y}</b>{r}</div>' for i,r in enumerate(rows)))
tlj.append(f'tl.fromTo("#rum",{{y:-18,opacity:0}},{{y:0,opacity:1,duration:0.3,ease:"power3.out"}},{rs+0.05:.3f});')
rst=[starts[i] for i in range(len(SEG)) if CH[i]=="rumusan"]
for i in range(4):
  t=[rs+0.3,rst[1],rst[2]-0.4,rst[3]][i]
  tlj.append(f'tl.fromTo("#rr{i}",{{x:-30,opacity:0}},{{x:0,opacity:1,duration:0.25,ease:"power2.out"}},{t:.3f});'); sfx.append(("pop",t))
# ---------- zoom per segment
for i,s0 in enumerate(starts):
  z,oy=ZM[i]
  tlj.append(f'tl.set("#stage",{{scale:{z},transformOrigin:"50% {oy}px"}},{s0:.3f});')
# hook
tlj.append('tl.fromTo("#hook .l1",{y:-40,opacity:0},{y:0,opacity:1,duration:0.3,ease:"power3.out"},0.05);')
tlj.append('tl.fromTo("#hook .l2",{scale:0.7,opacity:0},{scale:1,opacity:1,duration:0.35,ease:"back.out(2.2)"},0.3);')
tlj.append('tl.fromTo("#hook .l3",{opacity:0},{opacity:1,duration:0.3},0.8);')
tlj.append('tl.to("#hook",{opacity:0,duration:0.25},3.75);')
sfx.append(("whoosh",0.0))
# end card
tlj.append(f'tl.fromTo("#end .card",{{y:80,opacity:0}},{{y:0,opacity:1,duration:0.4,ease:"power3.out"}},{VID+0.05:.3f});')
tlj.append(f'tl.fromTo("#end li",{{x:-30,opacity:0}},{{x:0,opacity:1,duration:0.2,stagger:0.08,ease:"power2.out"}},{VID+0.35:.3f});')
tlj.append(f'tl.fromTo("#end .cta",{{scale:0.7,opacity:0}},{{scale:1,opacity:1,duration:0.35,ease:"back.out(2)"}},{VID+1.6:.3f});')
tlj.append(f'tl.to("#end .cta .s",{{scale:1.05,duration:0.45,yoyo:true,repeat:7,ease:"sine.inOut"}},{VID+2.0:.3f});')
sfx.append(("whoosh",VID)); sfx.append(("ding",VID+1.6))
SFXD={"pop":(0.12,0.4),"whoosh":(0.45,0.3),"ding":(0.5,0.35)}
sfx_html="\n".join(f'<audio id="sfx{i}" class="clip" src="assets/{k}.wav" data-start="{t:.3f}" data-duration="{SFXD[k][0]}" data-volume="{SFXD[k][1]}"></audio>' for i,(k,t) in enumerate(sorted(sfx,key=lambda x:x[1])))
DIFF=["Tulisan Xforce + body kit","Seat 2 tone","Meter fully digital","Skrin 12.3 inci","TPMS","Drive mode","nanoe X","Speaker Yamaha","Dash cam belakang","Dashboard Melange","Adaptive cruise"]
CSS=open(SP+"style.css").read()
H=f'''<!doctype html>
<html lang="ms" data-resolution="portrait">
<head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/>
<script src="assets/gsap.min.js"></script>
<style>
{CSS}
</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920">
  <img id="endbg" class="clip" src="assets/endbg.jpg" data-start="{VID-0.05:.3f}" data-duration="{END+0.05:.2f}"/>
  <div id="stage">
    <video id="base" class="clip" src="assets/base.mp4" data-start="0" data-duration="{VID}" data-has-audio="true" playsinline></video>
    {"".join(box_html)}
  </div>
  <div id="hook" class="clip" data-start="0" data-duration="4.0"><div class="l1">MITSUBISHI XFORCE</div><div class="l2">URBAN <i>vs</i> ULTIMATE</div><div class="l3">Semua beza · satu video</div></div>
  <div id="chip" class="clip" data-start="4.0" data-duration="{VID-4.0:.3f}"><b>KOMPILASI</b> · Faridah Mitsubishi Perak</div>
  {"".join(tag_html)}
  {"".join(lbl_html)}
  {"".join(card_html)}
  {rum}
  {"".join(cap_html)}
  <div id="end" class="clip" data-start="{VID:.3f}" data-duration="{END}">
    <div class="card"><h2>ULTIMATE <em>LEBIH:</em></h2><ul>{"".join(f"<li>{html.escape(d)}</li>" for d in DIFF)}</ul>
      <div class="foot">Selebihnya <b>SAMA</b> — AYC, chiller, auto hold, dash cam depan…</div></div>
    <div class="cta"><div class="q">URBAN <span class="x">ATAU</span> ULTIMATE?</div><div class="s3">Komen pilihan anda di bawah</div><div class="s"><span class="plus">+</span> FOLLOW <b>Faridah Mitsubishi Perak</b></div></div>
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
open(OUT,"w").write(H)
print("VID",VID,"TOTAL",TOTAL,"chunks",len(chunks),"facts",nfact)
for ch,s,e in spans("ch",CH): print("CH",ch,round(s,2),round(e,2))
