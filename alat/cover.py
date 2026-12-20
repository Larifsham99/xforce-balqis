# Cover the host's forearm (wrist -> elbow) with emoji stickers or a mosaic.
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
FONT="/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
_cache={}
def emoji_rgba(ch):
    if ch in _cache: return _cache[ch]
    f=ImageFont.truetype(FONT,109); im=Image.new("RGBA",(160,160),(0,0,0,0))
    ImageDraw.Draw(im).text((8,8),ch,font=f,embedded_color=True)
    a=np.array(im); ys,xs=np.where(a[...,3]>0); a=a[ys.min():ys.max()+1,xs.min():xs.max()+1]
    # sticker look: white border + soft shadow
    pad=14; A=np.zeros((a.shape[0]+2*pad,a.shape[1]+2*pad,4),np.uint8); A[pad:-pad,pad:-pad]=a
    al=A[...,3]; border=cv2.dilate(al,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15)))
    out=np.zeros_like(A); out[...,:3]=255; out[...,3]=border
    shadow=cv2.GaussianBlur(border,(0,0),4)
    base=np.zeros_like(A); base[...,3]=(shadow*0.35).astype(np.uint8)
    def over(dst,src):
        sa=src[...,3:4]/255.0; da=dst[...,3:4]/255.0; oa=sa+da*(1-sa)
        rgb=(src[...,:3]*sa+dst[...,:3]*da*(1-sa))/np.maximum(oa,1e-6)
        return np.concatenate([rgb,oa*255],-1).astype(np.uint8)
    res=over(over(base,out),A[...,[2,1,0,3]])   # to BGR
    _cache[ch]=res; return res
def paste(img,rgba,cx,cy,size,ang):
    h,w=rgba.shape[:2]; s=size/max(h,w)
    M=cv2.getRotationMatrix2D((w/2,h/2),ang,s); M[0,2]+=cx-w/2; M[1,2]+=cy-h/2
    st=cv2.warpAffine(rgba,M,(img.shape[1],img.shape[0]),flags=cv2.INTER_LINEAR,borderValue=(0,0,0,0))
    a=st[...,3:4].astype(np.float32)/255
    img[:]=(img*(1-a)+st[...,:3]*a).astype(np.uint8)
    return st[...,3]>128
def skin(img):
    ycc=cv2.cvtColor(img,cv2.COLOR_BGR2YCrCb)
    m=cv2.inRange(ycc,(40,133,80),(255,182,138))
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
    return cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((31,31),np.uint8))  # also swallows the watch
def forearm_mask(img,P):
    H,W=img.shape[:2]; yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    d=P[0]-P[9]; size=np.linalg.norm(d)+1e-3; d/=size
    c=P[0]-d*0.05*size                       # a touch toward the palm so the wrist is covered
    along=(xx-c[0])*d[0]+(yy-c[1])*d[1]
    sk=skin(img); n,lab,st,_=cv2.connectedComponentsWithStats(sk)
    keep=np.zeros(n,bool)
    for q in [P[0],P[0]+d*0.5*size]:
        x,y=int(np.clip(q[0],0,W-1)),int(np.clip(q[1],0,H-1))
        keep[np.unique(lab[max(0,y-15):y+15,max(0,x-15):x+15])]=True
    keep[0]=False
    return (keep[lab]&(along>0)).astype(np.uint8)*255, size, d
def cover(img,mask,style,seed=0):
    if mask.sum()<255*300: return img
    out=img.copy()
    if style=="blur":
        m=cv2.dilate(mask,np.ones((25,25),np.uint8))
        small=cv2.resize(img,(img.shape[1]//22,img.shape[0]//22),interpolation=cv2.INTER_AREA)
        mos=cv2.resize(small,(img.shape[1],img.shape[0]),interpolation=cv2.INTER_NEAREST)
        a=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),3)[...,None]
        return (img*(1-a)+mos*a).astype(np.uint8)
    seq={"love":["❤️"],"mix":["💖","💕","💗"],"black":["🖤"]}[style]
    rng=np.random.default_rng(seed)
    dist=cv2.distanceTransform((mask>0).astype(np.uint8),cv2.DIST_L2,5)
    rem=(mask>0).copy(); k=0
    for _ in range(14):                       # greedy: drop a sticker on the widest uncovered spot
        if rem.sum()<0.004*(mask>0).sum()+25: break
        dd=cv2.distanceTransform(rem.astype(np.uint8),cv2.DIST_L2,5)
        y,x=np.unravel_index(np.argmax(dd),dd.shape)
        r=max(dd[y,x],dist[y,x])
        size=max(3.6*r,120)
        cov=paste(out,emoji_rgba(seq[k%len(seq)]),x,y,size,rng.uniform(-18,18)); k+=1
        rem&=~cv2.erode(cov.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)
    return out
