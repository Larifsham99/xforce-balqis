import json,numpy as np
def gsm(a,sig):
  if sig<=0: return a
  r=int(3*sig); k=np.exp(-0.5*(np.arange(-r,r+1)/sig)**2); k/=k.sum()
  pad=np.pad(a,((r,r),(0,0)),mode='edge'); return np.array([ (pad[i:i+2*r+1]*k[:,None]).sum(0) for i in range(len(a))])
T=json.load(open("tracks2.json")); out={}
for n,d in T.items():
  C=np.array(d["c"]); lo=C.min(1); hi=C.max(1)
  ctr=(lo+hi)/2; wh=hi-lo
  ctr=gsm(ctr,2.5); wh=gsm(wh,10)
  b=np.hstack([ctr-wh/2,wh])
  out[n]={"t":d["t"],"b":b.round(1).tolist()}
  c=ctr; dv=np.abs(np.diff(c,axis=0)); acc=np.abs(np.diff(c,2,axis=0))
  print(f"{n:12s} speed max={dv.max():.1f} jerk med={np.median(acc):.2f} max={acc.max():.2f} w {wh[:,0].min():.0f}-{wh[:,0].max():.0f}")
json.dump(out,open("tracks_s.json","w"))
