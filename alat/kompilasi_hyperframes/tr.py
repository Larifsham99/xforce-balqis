import json,sys
from faster_whisper import WhisperModel
m=WhisperModel("large-v3",device="cpu",compute_type="int8",cpu_threads=4)
import numpy as np,wave
wv=wave.open("a.wav");A=np.frombuffer(wv.readframes(wv.getnframes()),np.int16).astype(np.float32)/32768
seg,_=m.transcribe(A,language="ms",word_timestamps=True,vad_filter=False,beam_size=5,
  initial_prompt="Mitsubishi Xforce Urban dan Ultimate. Seat leather, bucket seat, dua tone, meter semi digital, fully digital, player 8 inci, 12.3 inci, tyre pressure monitor, tilt angle, AYC Active Yaw Control, drive mode, battery voltage, wallpaper, speaker Yamaha, nanoe X, electric parking, auto hold, chiller, dash cam, dashboard melange, auto cruise, adaptive cruise, steering telescopic.")
out=[]
for s in seg:
  for w in s.words: out.append({"w":w.word.strip(),"s":round(w.start,2),"e":round(w.end,2),"p":round(w.probability,2)})
json.dump(out,open("words.json","w"),ensure_ascii=False,indent=0)
for w in out: print(w["s"],w["e"],w["p"],w["w"])
