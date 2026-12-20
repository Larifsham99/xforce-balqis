import json,subprocess,os
C=json.load(open("clips.json"))
FPS=30000/1001
SEG=[(a,round(a+round((b-a)*FPS)/FPS,4),v) for a,b,v,*_ in C]
json.dump(SEG,open("seg.json","w"))
os.makedirs("parts",exist_ok=True); L=[]
for i,(a,b,v) in enumerate(SEG):
  d=b-a; o=f"parts/p{i:02d}.mkv"; L.append(f"file '{o}'")
  # video from v, audio from a (may differ)
  subprocess.run(["ffmpeg","-v","error","-y","-ss",f"{max(v-2,0)}","-i","../full/full.mp4","-ss",f"{max(a-2,0)}","-i","../full/full.mp4",
   "-filter_complex",f"[0:v]trim={v-max(v-2,0)}:{v-max(v-2,0)+d},setpts=PTS-STARTPTS,fps=30000/1001[vo];[1:a]atrim={a-max(a-2,0)}:{a-max(a-2,0)+d},asetpts=PTS-STARTPTS,afade=t=in:d=0.025,afade=t=out:st={d-0.035:.3f}:d=0.035[ao]",
   "-map","[vo]","-map","[ao]","-c:v","libx264","-crf","12","-preset","fast","-pix_fmt","yuv420p","-c:a","pcm_s16le","-ar","48000",o],check=True)
open("list.txt","w").write("\n".join(L))
subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i","list.txt",
 "-vf","eq=saturation=1.12:contrast=1.05","-af","highpass=f=90,afftdn=nr=12:nf=-38,acompressor=threshold=-20dB:ratio=3:attack=5:release=120,loudnorm=I=-14:TP=-1.5:LRA=9",
 "-c:v","libx264","-crf","16","-preset","medium","-g","15","-pix_fmt","yuv420p","-threads","4","-c:a","aac","-b:a","192k","-ar","48000","../hf/komp/assets/base.mp4"],check=True)
print("total",sum(b-a for a,b,v in SEG))
