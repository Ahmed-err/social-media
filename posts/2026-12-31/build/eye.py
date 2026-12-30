# Eye plate -> animated frames: blink (upper lid sweeps to the lower lid) and pupil dilation.
import cv2, numpy as np, os, sys
src=cv2.imread('img/eye.png'); H,W=src.shape[:2]
out='build/eye'; os.makedirs(out,exist_ok=True)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
# lid curves traced on the plate (x, upper edge, lower edge, crease)
P=np.array([[90,1100,1104,1080],[160,1040,1106,960],[240,940,1112,840],[320,872,1124,740],[400,822,1142,660],[480,790,1160,610],[560,768,1172,585],[640,764,1172,578],[720,772,1160,584],[800,800,1130,604],[880,842,1086,650],[950,896,1030,730],[1000,945,985,810],[1050,962,966,900]],np.float32)
xs=np.arange(W); f=lambda i:np.interp(xs,P[:,0],P[:,i]).astype(np.float32)
U,L,C=f(1),f(2),f(3)
k=np.ones(61)/61
U,L,C=[np.convolve(np.pad(a,30,'edge'),k,'valid').astype(np.float32) for a in(U,L,C)]
L=np.maximum(L,U+1); fade=np.clip(np.minimum((xs-80)/60,(1060-xs)/60),0,1).astype(np.float32)
def blink(img,b):
    g=(L-U)*b*fade; Un=U+g            # new lid edge
    top=C-60                          # skin above starts stretching here
    s=(yy-top)/np.maximum(Un-top,1)   # stretch lid skin
    e=s**1.0
    my=np.where((yy>top)&(yy<=Un),top+e*(U-top),yy)
    # keep the lash line rigid: last 70px of lid move without stretch
    r=70.; top2=Un-r
    my=np.where((yy>top2)&(yy<=Un),yy-g,my)
    my=np.where((yy>top)&(yy<=top2),top+(yy-top)*(U-r-top)/np.maximum(top2-top,1),my)
    o=cv2.remap(img,xx,my.astype(np.float32),cv2.INTER_CUBIC)
    sh=np.clip(1-(yy-Un)/60,0,1)*(yy>Un)*b*.55
    return (o*(1-sh[...,None])).astype(np.uint8)
cx,cy,rp,ri=578.,946.,72.,196.
def dilate(k):
    d=np.hypot(xx-cx,yy-cy); a=np.arctan2(yy-cy,xx-cx); R=rp*k
    s=np.where(d<R,d*rp/R,np.where(d<ri,rp+(d-R)*(ri-rp)/(ri-R),d)).astype(np.float32)
    # glints stay put: only warp below the reflections smoothly
    return cv2.remap(src,(cx+s*np.cos(a)).astype(np.float32),(cy+s*np.sin(a)).astype(np.float32),cv2.INTER_CUBIC)
for i in range(13): cv2.imwrite(f'{out}/d{i:02d}.jpg',dilate(.86+.5*i/12),[1,93])
for i,b in enumerate([.22,.5,.8,1.0]): cv2.imwrite(f'{out}/b{i}.jpg',blink(src,b),[1,93])
sheet=[cv2.resize(cv2.imread(f'{out}/{n}.jpg')[450:1450],(500,434)) for n in('d00','d12','b0','b1','b2','b3')]
cv2.imwrite('/tmp/claude-0/s/922289675591/scratchpad/eyes.jpg',np.vstack([np.hstack(sheet[:3]),np.hstack(sheet[3:])]))
