# frames + cutouts for the CAPO site (run from clients/dal-capo, args: dir with b/ and g/ frames)
import cv2,numpy as np,sys
from multiprocessing import Pool
S=sys.argv[1]+'/'
# --- clip 1: lift the dusty pink so it matches clip 2
lut=np.clip(255*(np.arange(256)/255)**0.70,0,255).astype(np.uint8)
def hero(i):
    im=cv2.LUT(cv2.imread(S+f'b/{i+22:03d}.jpg'),lut)
    h=cv2.cvtColor(im,cv2.COLOR_BGR2HSV).astype(np.float32);h[...,1]=np.clip(h[...,1]*1.22,0,255)
    cv2.imwrite(f'site/f1/{i:03d}.jpg',cv2.cvtColor(h.astype(np.uint8),cv2.COLOR_HSV2BGR),[1,84])
# --- clip 2: static camera, so paint the jug and the stray strawberries out with a clean plate
g=lambda n:cv2.imread(S+f'g/{n:03d}.jpg').astype(np.float32)
plate=np.median(np.stack([g(n) for n in range(40,84,4)]),0)
m=np.zeros((720,1280),np.float32);m[:158,388:]=1;m[158:,462:]=1;m=cv2.GaussianBlur(m,(0,0),4)[...,None]
def glass(i):
    cv2.imwrite(f'site/f2/{i:03d}.jpg',np.clip(g(i+4)*(1-m)+plate*m,0,255).astype(np.uint8),[1,86])
def cut(im,box,name,s=2):
    x0,y0,x1,y1=box;c=im[y0:y1,x0:x1];h=cv2.cvtColor(c,cv2.COLOR_BGR2HSV)
    bg=np.median(np.concatenate([c[:4].reshape(-1,3),c[-4:].reshape(-1,3)]),0)
    a=((np.abs(c.astype(float)-bg).sum(2)>70)&(h[...,1]>75)).astype(np.uint8)*255
    a=cv2.morphologyEx(a,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
    n,l,st,_=cv2.connectedComponentsWithStats(a);k=1+st[1:,4].argmax();a=np.where(l==k,255,0).astype(np.uint8)
    cs,_=cv2.findContours(a,0,1);a[:]=0;cv2.drawContours(a,cs,-1,255,-1)
    x,y,w,hh=st[k][:4];p=4;sl=np.s_[max(0,y-p):y+hh+p,max(0,x-p):x+w+p]
    c=cv2.resize(c[sl],None,fx=s,fy=s,interpolation=cv2.INTER_LANCZOS4);a=cv2.resize(a[sl],None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC)
    a=cv2.GaussianBlur(cv2.erode(a,np.ones((3,3),np.uint8)),(0,0),1.6);cv2.imwrite(f'site/{name}.png',np.dstack([c,a]))
if __name__=='__main__':
    with Pool(4) as p: p.map(hero,range(130));p.map(glass,range(110))
    f=cv2.imread(S+'b/192.jpg');cut(f,(40,90,320,320),'s-whole')
    cut(f,(590,180,850,356),'s-half')
    # brand + product cutouts from the real images in web/
    def poly(src,pts,name,k):
        im=cv2.imread(src)[...,:3];m=np.zeros(im.shape[:2],np.uint8);cv2.fillPoly(m,[np.array(pts,np.int32)],255)
        m=cv2.GaussianBlur(m,(0,0),.8);x,y,w,h=cv2.boundingRect(np.array(pts,np.int32));o=np.dstack([im,m])[y:y+h,x:x+w]
        cv2.imwrite(f'site/{name}.png',cv2.resize(o,None,fx=k,fy=k,interpolation=cv2.INTER_LANCZOS4))
    P=[(174,140),(362,124),(492,188),(480,196),(440,200),(434,326),(424,344),(262,357),(236,346),(220,310),(212,226),(200,216)]
    poly('web/delights.png',[(x*.95625,y*1.1333) for x,y in P],'delights',2)
    L=cv2.imread('web/logo.png')[...,:3];h,w=L.shape[:2];ff=np.zeros((h+2,w+2),np.uint8)
    for q in ((2,2),(w-3,2),(2,h-3),(w-3,h-3),(w//2,2)): cv2.floodFill(L.copy(),ff,q,0,(16,)*3,(16,)*3,4|cv2.FLOODFILL_MASK_ONLY|cv2.FLOODFILL_FIXED_RANGE|(255<<8))
    a=255-ff[1:-1,1:-1];a=cv2.GaussianBlur(cv2.erode(a,np.ones((3,3),np.uint8)),(0,0),.8);o=np.dstack([L,a])
    ys=np.where((a>120).sum(1)==0)[0];mid=[y for y in ys if 150<y<260];mid=mid[len(mid)//2] if mid else 205;print('logo split',mid)
    for nm,part in (('word',o[:mid]),('mascot',o[mid:])):
        yy,xx=np.where(part[...,3]>120);part=part[yy.min():yy.max()+1,xx.min():xx.max()+1];cv2.imwrite(f'site/{nm}.png',cv2.resize(part,None,fx=2,fy=2,interpolation=cv2.INTER_LANCZOS4))
