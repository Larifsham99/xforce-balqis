import json,subprocess
# (audio_start, audio_end, video_start)
SEG=[(4.62,14.06,None),(14.38,16.04,16.62),(18.10,20.72,18.30),(21.24,23.62,None),(24.30,28.04,None)]
SEG=[(a,b,v if v is not None else a) for a,b,v in SEG]
json.dump(SEG,open("seg.json","w"))
f=[]
for i,(a,b,v) in enumerate(SEG):
  d=b-a
  f.append(f"[0:v]trim={v}:{v+d},setpts=PTS-STARTPTS[v{i}]")
  f.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.025,afade=t=out:st={d-0.035:.3f}:d=0.035[a{i}]")
n=len(SEG)
f.append("".join(f"[v{i}][a{i}]" for i in range(n))+f"concat=n={n}:v=1:a=1[cv][ca]")
f.append("[cv]eq=saturation=1.12:contrast=1.05[vo]")
f.append("[ca]highpass=f=90,afftdn=nr=12:nf=-38,acompressor=threshold=-20dB:ratio=3:attack=5:release=120,loudnorm=I=-14:TP=-1.5:LRA=9[ao]")
subprocess.run(["ffmpeg","-v","error","-y","-i","src.mp4","-filter_complex",";".join(f),"-map","[vo]","-map","[ao]",
 "-c:v","libx264","-crf","16","-preset","medium","-g","15","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-ar","48000","../hf/ep2/assets/base.mp4"],check=True)
print("total",sum(b-a for a,b,v in SEG))
