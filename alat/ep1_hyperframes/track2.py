import cv2,json,numpy as np
cap=cv2.VideoCapture("src62.mp4"); FPS=30000/1001; G=[]
while True:
  ok,f=cap.read()
  if not ok: break
  G.append(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY))
T=[("xforce",12.5,(205,735,295,44),11.0,15.5),
   ("urban_bonet",20.6,(300,620,400,100),19.8,21.62),
   ("spoiler_ult",30.6,(30,470,660,260),30.4,32.93),
   ("urban_h",44.8,(160,580,480,140),44.6,47.12),
   ("ult_h",46.6,(150,600,180,90),46.2,47.12),
   ("ult_h2",48.0,"csrt",47.5,49.42),
   ("ult_k",53.0,(320,495,220,90),52.0,56.55)]
LK=dict(winSize=(31,31),maxLevel=4,criteria=(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,30,0.01))
def feats(g,box):
  x,y,w,h=box; m=np.zeros_like(g); pad=0.15
  x0,y0=int(max(0,x-w*pad)),int(max(0,y-h*pad)); x1,y1=int(min(g.shape[1],x+w*(1+pad))),int(min(g.shape[0],y+h*(1+pad)))
  m[y0:y1,x0:x1]=255
  return cv2.goodFeaturesToTrack(g,300,0.01,5,mask=m)
def run(i0,i1,step,box):
  corners=np.array([[box[0],box[1]],[box[0]+box[2],box[1]],[box[0]+box[2],box[1]+box[3]],[box[0],box[1]+box[3]]],np.float32)
  res={i0:corners.copy()}; p=feats(G[i0],box); i=i0
  while i!=i1:
    j=i+step
    for attempt in range(2):
      q,st,_=cv2.calcOpticalFlowPyrLK(G[i],G[j],p,None,**LK)
      r,st2,_=cv2.calcOpticalFlowPyrLK(G[j],G[i],q,None,**LK)
      good=(st[:,0]==1)&(st2[:,0]==1)&(np.linalg.norm(r-p,axis=2)[:,0]<1.0)
      if good.sum()>=8: break
      x,y=corners.min(0); X,Y=corners.max(0); p=feats(G[i],(x-0.3*(X-x),y-0.6*(Y-y),1.6*(X-x),2.2*(Y-y)))
    if good.sum()<3:
      res[j]=corners.copy(); i=j; continue
    M,inl=cv2.estimateAffinePartial2D(p[good],q[good],method=cv2.RANSAC,ransacReprojThreshold=2.0)
    if M is None: M=np.array([[1,0,0],[0,1,0]],np.float32)
    corners=cv2.transform(corners[None],M)[0]; res[j]=corners.copy()
    x,y=corners.min(0); X,Y=corners.max(0)
    p=q[good][inl[:,0]==1].reshape(-1,1,2) if inl is not None else q[good].reshape(-1,1,2)
    if len(p)<40: p=feats(G[j],(x,y,X-x,Y-y))
    i=j
  return res
out={}; prev=None
for name,t0,bb,a,b in T:
  if bb=="csrt":
    o=json.load(open("tracks.json"))["ult_h"]; k=min(range(len(o["t"])),key=lambda k:abs(o["t"][k]-t0)); bb=tuple(o["b"][k])
  i0=round(t0*FPS); r=run(i0,round(b*FPS),1,bb); r.update(run(i0,round(a*FPS),-1,bb))
  ks=sorted(r); C=np.array([r[k] for k in ks])  # n,4,2
  out[name]={"t":[round(k/FPS,4) for k in ks],"c":C.round(2).tolist()}
  print(name,len(ks))
# ult_h2 init: take ult_h box mapped by flow across the cut is unreliable -> handled below
json.dump(out,open("tracks2.json","w"))
