import cv2,json,numpy as np
cap=cv2.VideoCapture("src62.mp4"); FPS=30000/1001; frames=[]
while True:
  ok,f=cap.read()
  if not ok: break
  frames.append(f)
print("frames",len(frames))
T=[ # id, init time, bbox, from, to
 ("xforce",12.5,(205,735,295,44),10.55,15.55),
 ("urban_bonet",20.6,(300,620,400,100),19.4,21.7),
 ("spoiler_ult",30.6,(30,470,660,260),29.9,32.8),
 ("urban_h",44.8,(160,580,480,140),44.5,46.3),
 ("ult_h",46.6,(150,600,180,90),46.0,49.5),
 ("ult_k",53.0,(320,495,220,90),51.8,56.6),
]
out={}
def run(i0,i1,step,bb):
  tr=cv2.TrackerCSRT_create(); tr.init(frames[i0],bb); res={i0:list(bb)}
  i=i0+step
  while (i<=i1 if step>0 else i>=i1):
    ok,b=tr.update(frames[i]); res[i]=[int(v) for v in b] if ok else res[i-step]; i+=step
  return res
for name,t0,bb,a,b in T:
  i0=round(t0*FPS); r=run(i0,round(b*FPS),1,bb); r.update(run(i0,round(a*FPS),-1,bb))
  ks=sorted(r); arr=np.array([r[k] for k in ks],float)
  # smooth
  k=5; pad=np.pad(arr,((k,k),(0,0)),mode='edge'); sm=np.array([pad[j:j+2*k+1].mean(0) for j in range(len(arr))])
  out[name]={"t":[round(x/FPS,3) for x in ks],"b":[[round(v,1) for v in s] for s in sm]}
  print(name,len(ks),sm[0].round(),sm[len(sm)//2].round(),sm[-1].round())
json.dump(out,open("tracks.json","w"))
# debug video of boxes
