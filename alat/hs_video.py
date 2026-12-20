# Thumb-hole handsock over the host's arm, frame by frame.
import sys, subprocess, numpy as np, cv2, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
src, dst, ss, dur = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
MODEL="/tmp/claude-0/s/732462277913/scratchpad/hand_landmarker.task"
W,H,FPS=720,1280,30000/1001
det=vision.HandLandmarker.create_from_options(vision.HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=MODEL),running_mode=vision.RunningMode.VIDEO,
    num_hands=2,min_hand_detection_confidence=0.3,min_hand_presence_confidence=0.3,min_tracking_confidence=0.3))
rd=subprocess.Popen(["ffmpeg","-v","error","-ss",str(ss),"-t",str(dur),"-i",src,"-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
wr=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r","30000/1001","-i","-",
    "-ss",str(ss),"-t",str(dur),"-i",src,"-map","0:v","-map","1:a?","-c:v","libx264","-crf","18","-preset","medium","-pix_fmt","yuv420p","-c:a","aac","-shortest",dst],stdin=subprocess.PIPE)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
rng=np.random.default_rng(1)
def skin(img):
    ycc=cv2.cvtColor(img,cv2.COLOR_BGR2YCrCb)
    m=cv2.inRange(ycc,(40,133,80),(255,182,138))
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
    return cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
def capsule(m,pts,r):
    for a,b in zip(pts[:-1],pts[1:]): cv2.line(m,tuple(map(int,a)),tuple(map(int,b)),255,int(2*r))
    for p in pts: cv2.circle(m,tuple(map(int,p)),int(r),255,-1)
qa=open(dst+'.qa.tsv','w'); prev=None; lost=0; prevmask=None; i=0; stats=[0,0]
while True:
    buf=rd.stdout.read(W*H*3)
    if len(buf)<W*H*3: break
    img=np.frombuffer(buf,np.uint8).reshape(H,W,3).copy()
    r=det.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(img,cv2.COLOR_BGR2RGB)),int(i*1000/FPS))
    i+=1
    P=None
    if r.hand_landmarks:
        # pick the hand nearest the bottom/right (host's hand) = largest bbox
        best=max(r.hand_landmarks,key=lambda L:(max(p.x for p in L)-min(p.x for p in L))*(max(p.y for p in L)-min(p.y for p in L)))
        P=np.array([[p.x*W,p.y*H] for p in best],np.float32)
        if prev is not None and lost==0: P=0.6*P+0.4*prev   # temporal smoothing
        prev=P; lost=0
    elif prev is not None and lost<8:
        P=prev; lost+=1
    else:
        prev=None
    out=img
    if P is not None:
        stats[0]+=1
        size=np.linalg.norm(P[0]-P[9])+1e-3
        mcp=P[[5,9,13,17]]; w=P[0]
        # hem line through knuckles, nudged a little toward the wrist
        c=mcp.mean(0); d=mcp[0]-mcp[3]; d/=np.linalg.norm(d)+1e-6
        nrm=np.array([-d[1],d[0]]);
        if np.dot(w-c,nrm)<0: nrm=-nrm
        c=c+nrm*0.08*size
        along=(xx-c[0])*nrm[0]+(yy-c[1])*nrm[1]
        sk=skin(img)
        # keep only skin blobs that belong to this arm (touch the wrist / palm)
        n,lab,st,_=cv2.connectedComponentsWithStats(sk)
        keep=np.zeros(n,bool)
        for q in [P[0],P[0]+(P[0]-P[9])*0.6,(P[0]+P[9])/2,P[1]]:
            x,y=int(np.clip(q[0],0,W-1)),int(np.clip(q[1],0,H-1))
            win=lab[max(0,y-15):y+15,max(0,x-15):x+15]
            keep[np.unique(win)]=True
        keep[0]=False
        sk=np.where(keep[lab],255,0).astype(np.uint8)
        m=((sk>0)&(along>0)).astype(np.uint8)*255
        th=np.zeros_like(m)
        capsule(th,[P[1]*0.35+P[2]*0.65,P[2],P[3],P[4]],0.17*size)
        m[th>0]=0
        m=(cv2.GaussianBlur(m.astype(np.float32),(0,0),5)>127).astype(np.uint8)*255
        m=((m>0)&(sk>0)).astype(np.uint8)*255
        if prevmask is not None and lost==0:
            m=((0.7*m+0.3*prevmask)>127).astype(np.uint8)*255
        prevmask=m
        if m.any():
            stats[1]+=1
            arm=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),1.3)
            lum=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY).astype(np.float32)
            shade=cv2.GaussianBlur(lum,(0,0),5)-lum[m>0].mean()
            fab=np.clip(26+0.32*shade,6,90)[...,None]*np.ones(3,np.float32)+np.array([3,1,0],np.float32)
            inner=cv2.GaussianBlur((m>0).astype(np.float32),(0,0),7)
            fab+=(np.clip((0.8-inner)*1.5,0,1)*7)[...,None]
            s=0.08*size/6
            fab+=(np.exp(-((along-5*s)/(3*s))**2)*10+np.exp(-((along-9*s)/(0.8*s+0.3))**2)*7)[...,None]
            fab+=rng.normal(0,1.5,fab.shape).astype(np.float32)
            o=img.astype(np.float32)
            near=(cv2.dilate(m,np.ones((9,9),np.uint8))>0)&(m==0)&(sk>0)
            o[near]*=0.85
            out=np.clip(o*(1-arm[...,None])+fab*arm[...,None],0,255).astype(np.uint8)
    else:
        prevmask=None
        sk=skin(img); n,lab,st,_=cv2.connectedComponentsWithStats(sk)
        for k in range(1,n):
            x,y,w_,h_,a=st[k]
            if a>6000 and (y+h_>=H-2 or x<=1 or x+w_>=W-2):
                qa.write(f"{i-1}\t{(i-1)/FPS+ss:.2f}\t{a}\n"); break
    wr.stdin.write(out.tobytes())
wr.stdin.close(); wr.wait()
print(f"frames={i} hand_tracked={stats[0]} covered={stats[1]}",file=sys.stderr)
