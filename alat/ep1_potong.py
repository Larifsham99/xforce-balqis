import json, subprocess
SP="/tmp/claude-0/s/732462277913/scratchpad/"
SRC=SP+"out/xforce_hati_merah_full.mp4"
OUT="/home/user/xforce-balqis/episod/EP1_boleh_teka_mana_urban.mp4"
SEG=[(0.0,15.5),(17.4,22.6),(23.8,27.25),(27.25,30.45),(32.5,36.95),(42.0,49.3),(51.8,56.55),(57.25,58.4)]
END=3.2
words=json.load(open(SP+"words60.json"))
fix={"2":"dua","boot":"","dia.":"dia.","Ok,":"","Ok.":"","Xforce":"XFORCE","Xforce.":"XFORCE.","Xforce,":"XFORCE,"}
def src2out(t):
    acc=0
    for a,b in SEG:
        if a<=t<b: return acc+(t-a)
        acc+=b-a
    return None
total=sum(b-a for a,b in SEG)
# caption chunks: up to 3 words, break on punctuation
chunks=[]; cur=[]
for w in words:
    o=src2out(w["s"]+0.02)
    if o is None: continue
    txt=fix.get(w["w"],w["w"])
    if not txt: continue
    cur.append((o,src2out(min(w["e"],w["s"]+0.9)) or o+0.3,txt))
    if len(cur)>=3 or txt[-1] in ".,?": chunks.append(cur); cur=[]
if cur: chunks.append(cur)
def ts(t):
    t=max(t,0); h=int(t//3600); m=int(t%3600//60); s=t%60; return f"{h}:{m:02d}:{s:05.2f}"
ev=[]
for i,c in enumerate(chunks):
    s=c[0][0]; e=chunks[i+1][0][0] if i+1<len(chunks) else total
    e=min(e,c[-1][1]+0.6)
    text=" ".join(x[2] for x in c).upper().rstrip(".,")
    ev.append(f"Dialogue: 1,{ts(s)},{ts(e)},Cap,,0,0,0,,{text}")
def title(a,b,style,text): ev.append(f"Dialogue: 2,{ts(a)},{ts(b)},{style},,0,0,0,,{text}")
o=src2out
title(0,3.6,"Hook","{\\fad(150,200)}URBAN vs ULTIMATE")
title(0,3.6,"Sub","{\\fad(150,200)}Warna sama. Boleh teka beza dia?")
title(o(10.7),o(22.5),"Label","{\\fad(150,150)}BEZA #1: Tulisan XFORCE")
title(o(23.8),o(56.5),"Label","{\\fad(150,150)}BEZA #2: Spoiler belakang")
title(o(57.25),total,"Hook","{\\fad(100,0)}YANG LAIN? SEMUA SAMA!")
title(total,total+END,"End","{\\fad(200,0)}Korang pilih mana?\\N{\\c&H3A8BFF&}URBAN{\\c&HFFFFFF&} atau {\\c&H00D7FF&}ULTIMATE{\\c&HFFFFFF&}?")
title(total,total+END,"EndSub","{\\fad(300,0)}Komen di bawah\\NEP 2: Rahsia kabin Urban")
ass=f"""[Script Info]
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1280
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,DejaVu Sans,44,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,4,2,2,40,40,300,1
Style: Hook,DejaVu Sans,58,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,5,3,8,30,30,190,1
Style: Sub,DejaVu Sans,36,&H0000E5FF,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,4,2,8,30,30,270,1
Style: Label,DejaVu Sans,38,&H00FFFFFF,&H00FFFFFF,&H001E1ED6,&H001E1ED6,1,0,0,0,100,100,0,0,3,10,0,8,30,30,190,1
Style: End,DejaVu Sans,54,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,5,3,5,30,30,0,1
Style: EndSub,DejaVu Sans,36,&H0000E5FF,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,4,2,2,30,30,380,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""+"\n".join(ev)+"\n"
open(SP+"ep1.ass","w").write(ass)
# filtergraph
f=[]; n=len(SEG)
for i,(a,b) in enumerate(SEG):
    f.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS[v{i}]")
    f.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={b-a-0.04:.2f}:d=0.04[a{i}]")
f.append("".join(f"[v{i}][a{i}]" for i in range(n))+f"concat=n={n}:v=1:a=1[cv][ca]")
f.append(f"[cv]eq=saturation=1.15:contrast=1.06,tpad=stop_mode=clone:stop_duration={END}[tv]")
f.append(f"[tv]split[m][e];[e]trim=start={total},setpts=PTS-STARTPTS,eq=brightness=-0.25,boxblur=6[eb];[m]trim=0:{total},setpts=PTS-STARTPTS[mb];[mb][eb]concat=n=2:v=1:a=0,subtitles={SP}ep1.ass[vo]")
f.append(f"[ca]apad=pad_dur={END}[ao]")
subprocess.run(["ffmpeg","-v","error","-y","-i",SRC,"-filter_complex",";".join(f),"-map","[vo]","-map","[ao]",
  "-c:v","libx264","-crf","19","-preset","medium","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-t",str(total+END),"-movflags","+faststart",OUT],check=True)
print("total",round(total+END,1))
