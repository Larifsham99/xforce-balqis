import sys, subprocess, numpy as np, cv2, mediapipe as mp
sys.path.insert(0,"/tmp/claude-0/s/732462277913/scripts")
from cover import emoji_rgba, paste, forearm_mask
from mediapipe.tasks.python import vision, BaseOptions
src,dst,ss,dur=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4])
W,H,FPS=720,1280,30000/1001
det=vision.HandLandmarker.create_from_options(vision.HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path="/tmp/claude-0/s/732462277913/scratchpad/hand_landmarker.task"),
    running_mode=vision.RunningMode.VIDEO,num_hands=2,min_hand_detection_confidence=0.3,
    min_hand_presence_confidence=0.3,min_tracking_confidence=0.3))
rd=subprocess.Popen(["ffmpeg","-v","error","-ss",str(ss),"-t",str(dur),"-i",src,"-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
wr=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r","30000/1001","-i","-",
    "-ss",str(ss),"-t",str(dur),"-i",src,"-map","0:v","-map","1:a?","-c:v","libx264","-crf","18","-preset","medium",
    "-pix_fmt","yuv420p","-c:a","aac","-shortest",dst],stdin=subprocess.PIPE)
HEART=emoji_rgba("❤️"); ANG=[-12,9,-5,14,-10,6,-15,11]
qa=open(dst+".qa.tsv","w"); prev=None; lost=0; i=0; n_cov=0; n_extra=0
while True:
    buf=rd.stdout.read(W*H*3)
    if len(buf)<W*H*3: break
    img=np.frombuffer(buf,np.uint8).reshape(H,W,3).copy()
    r=det.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(img,cv2.COLOR_BGR2RGB)),int(i*1000/FPS)); i+=1
    P=None
    if r.hand_landmarks:
        best=max(r.hand_landmarks,key=lambda L:(max(p.x for p in L)-min(p.x for p in L))*(max(p.y for p in L)-min(p.y for p in L)))
        P=np.array([[p.x*W,p.y*H] for p in best],np.float32)
        if prev is not None and lost==0: P=0.5*P+0.5*prev
        prev=P; lost=0
    elif prev is not None and lost<8: P=prev; lost+=1
    else: prev=None
    if P is not None:
        m,size,d=forearm_mask(img,P)
        if (m>0).sum()>300:
            n_cov+=1
            rem=m>0
            # stable chain of hearts along the forearm axis, starting at the wrist
            for k in range(12):
                c=P[0]+d*(0.15*size+k*0.8*size)
                if not(-size<c[0]<W+size and -size<c[1]<H+size): break
                cov=paste(img,HEART,c[0],c[1],1.55*size,ANG[k%8])
                rem&=~cov
            # patch any skin the chain missed (bent wrist, wide arm near the edge)
            for _ in range(6):
                if rem.sum()<60: break
                dd=cv2.distanceTransform(rem.astype(np.uint8),cv2.DIST_L2,5)
                y,x=np.unravel_index(np.argmax(dd),dd.shape)
                if dd[y,x]<3: break
                cov=paste(img,HEART,x,y,max(3.6*dd[y,x],0.9*size),ANG[(x+y)%8]); rem&=~cov; n_extra+=1
            if rem.sum()>400: qa.write(f"{(i-1)/FPS+ss:.2f}\tleft={rem.sum()}\n")
    else:
        from cover import skin
        sk=skin(img); n,lab,st,_=cv2.connectedComponentsWithStats(sk)
        for k in range(1,n):
            x,y,w_,h_,a=st[k]
            if a>6000 and (y+h_>=H-2 or x<=1 or x+w_>=W-2): qa.write(f"{(i-1)/FPS+ss:.2f}\tnohand_skin={a}\n"); break
    wr.stdin.write(img.tobytes())
wr.stdin.close(); wr.wait()
print(f"frames={i} covered={n_cov} extra={n_extra}",file=sys.stderr)
