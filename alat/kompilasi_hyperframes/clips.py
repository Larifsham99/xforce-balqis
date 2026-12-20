import json,numpy as np,wave
W=json.load(open("words.json"))
wv=wave.open("a.wav");A=np.frombuffer(wv.readframes(wv.getnframes()),np.int16).astype(np.float32)/32768
def db(t): x=A[int(t*16000):int((t+0.02)*16000)]; return 20*np.log10(np.sqrt((x**2).mean())+1e-9)
# (audio_from, audio_to, video_start or None, chapter, fact)
C=[(0.0,4.97,None,"intro",None),(5.05,10.33,None,"intro",None),
 (10.58,15.50,None,"luar","xforce"),(17.52,21.62,None,"luar","xforce"),(23.20,27.25,None,"luar","bodykit"),(27.25,30.03,30.15,"luar","bodykit"),
 
 (106.6,111.24,None,"seat","seat1"),(111.88,116.80,None,"seat","seat2"),
 (126.14,132.14,None,"meter","meter"),(133.22,136.70,None,"meter","meter"),
 (143.80,146.24,None,"meter","skrin"),(149.76,152.80,None,"meter","skrin"),
 (167.70,169.58,None,"ciri","tpms"),(271.52,272.62,166.0,"ciri","tpms"),
 (175.0,177.52,None,"ciri","avionik"),(178.64,180.16,None,"ciri","avionik"),(185.44,186.66,None,"ciri","avionik"),
 (190.64,192.10,None,"ciri","ayc"),(192.40,195.92,None,"ciri","ayc"),(199.74,201.30,None,"ciri","ayc"),
 (202.10,203.78,None,"ciri","drive"),(204.02,206.08,None,"ciri","drive"),(212.86,214.24,None,"ciri","drive"),
 (231.42,232.58,None,"ciri","batt"),(233.18,234.82,None,"ciri","batt"),
 (239.82,241.34,None,"ciri","wall"),(261.16,262.28,None,"ciri","wall"),
 (314.02,317.38,None,"audio","speaker"),(322.18,323.72,None,"audio","speaker"),
 (324.44,325.58,None,"selesa","aircon"),(325.94,327.52,None,"selesa","aircon"),(328.34,330.32,None,"selesa","aircon"),
 (332.30,333.10,None,"selesa","gear"),(336.44,338.08,None,"selesa","gear"),
 (341.46,342.70,None,"selesa","chiller"),(343.44,345.18,None,"selesa","chiller"),(348.90,349.64,None,"selesa","chiller"),
 (356.62,357.00,None,"kabin","dashcam"),(358.64,361.72,None,"kabin","dashcam"),(363.02,364.58,None,"kabin","dashcam"),(366.38,367.72,None,"kabin","dashcam"),
 (374.14,375.54,None,"kabin","lampu"),(377.48,378.54,None,"kabin","lampu"),
 (385.80,387.90,None,"kabin","dashboard"),(388.58,390.62,None,"kabin","dashboard"),(391.18,395.02,None,"kabin","dashboard"),
 (427.00,429.22,None,"kabin","seatbelt"),
 (448.20,451.56,None,"stereng","cruise"),
 (455.04,455.94,None,"stereng","tele"),(458.24,459.66,None,"stereng","tele"),(461.58,464.12,None,"stereng","tele"),
 (401.24,403.58,110.0,"rumusan",None),(403.84,405.02,130.5,"rumusan",None),(405.02,407.32,345.5,"rumusan",None),
 (410.10,410.88,359.0,"rumusan",None),(412.70,413.68,459.0,"rumusan",None)]
out=[]
for a,b,v,ch,f in C:
  ws=[w for w in W if w["s"]>=a-0.12 and w["e"]<=b+0.15]
  if not ws: print("EMPTY",a,b); continue
  prev=max([w["e"] for w in W if w["e"]<=ws[0]["s"]+0.001] or [0]); nxt=min([w["s"] for w in W if w["s"]>=ws[-1]["e"]-0.001] or [1e9])
  s=max(ws[0]["s"]-0.07,prev+0.02); e=min(ws[-1]["e"]+0.10,nxt-0.02)
  # extend end while still voiced (word tail), max +0.15
  t=e
  while t<min(e+0.15,nxt-0.03) and db(t)>-30: t+=0.02
  e=round(t,2); s=round(s,2)
  out.append([s,e,v if v is not None else s,ch,f])
  print(f"{s:7.2f}-{e:7.2f} v={out[-1][2]:7.2f} {ch:8s} {f or '':9s}", " ".join(w["w"] for w in ws))
json.dump(out,open("clips.json","w"))
print("total",round(sum(e-s for s,e,*_ in out),1))
