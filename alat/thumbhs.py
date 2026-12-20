import cv2, numpy as np, json, sys
SP="/tmp/claude-0/s/732462277913/scratchpad/"
CFG=json.load(open(sys.argv[1])); dbg=len(sys.argv)>2
def skin_mask(img):
    ycc=cv2.cvtColor(img,cv2.COLOR_BGR2YCrCb)
    m=cv2.inRange(ycc,(40,133,80),(255,182,138))
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((21,21),np.uint8))
    # keep largest blob (the arm/hand)
    n,lab,st,_=cv2.connectedComponentsWithStats(m)
    if n>1: k=1+np.argmax(st[1:,4]); m=np.where(lab==k,255,0).astype(np.uint8)
    return cv2.dilate(m,np.ones((5,5),np.uint8))
def poly(shape,pts):
    m=np.zeros(shape,np.uint8); cv2.fillPoly(m,[np.array(pts,np.int32)],255); return m
for name,c in CFG.items():
    img=cv2.imread(SP+f"cand/{name}.jpg"); H,W=img.shape[:2]
    cx,cy=c["hem"]; nx,ny=c["n"]; l=np.hypot(nx,ny); nx,ny=nx/l,ny/l
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    along=(xx-cx)*nx+(yy-cy)*ny
    sk=skin_mask(img)
    m=((sk>0)&(along>0)).astype(np.uint8)*255
    m[poly(m.shape,c["thumb"])>0]=0
    if "limit" in c: m&=poly(m.shape,c["limit"])
    # round off corners (thumb hole becomes a smooth U, silhouette loses jaggies)
    m=(cv2.GaussianBlur(m.astype(np.float32),(0,0),5)>127).astype(np.uint8)*255
    m=((m>0)&(sk>0)).astype(np.uint8)*255
    w=poly(m.shape,c["watch"])
    if dbg:
        d=img.copy(); d[m>0]=(0.4*d[m>0]+[0,0,150]).astype(np.uint8)
        cv2.polylines(d,[np.array(c["thumb"],np.int32)],True,(0,255,255),2)
        cv2.imwrite(SP+f"out/tdbg_{name}.jpg",d); continue
    arm=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),1.3)
    arm*=1-cv2.GaussianBlur(w.astype(np.float32)/255,(0,0),1.2)
    lum=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY).astype(np.float32)
    shade=cv2.GaussianBlur(lum,(0,0),5)-lum[m>0].mean()
    fab=np.clip(26+0.32*shade,6,90)[...,None]*np.ones(3,np.float32)+np.array([3,1,0],np.float32)
    inner=cv2.GaussianBlur((m>0).astype(np.float32),(0,0),7)
    fab+=(np.clip((0.8-inner)*1.5,0,1)*7)[...,None]
    # folded hem: slightly lighter band + stitch line
    hem=np.exp(-((along-5)/3.0)**2)*10 + np.exp(-((along-9)/0.8)**2)*7
    fab+=hem[...,None]
    fab+=np.random.default_rng(1).normal(0,1.5,fab.shape).astype(np.float32)
    out=img.astype(np.float32)
    # soft contact shadow on skin just past the hem
    sh=np.clip(1-np.exp(-np.clip(-along,0,None)/4.0),0,1)
    near=(cv2.dilate(m,np.ones((9,9),np.uint8))>0)&(m==0)&(sk>0)
    out[near]*=0.85
    res=out*(1-arm[...,None])+fab*arm[...,None]
    cv2.imwrite(SP+f"out/{name}_thumb.jpg",np.clip(res,0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,95])
    print("ok",name)
