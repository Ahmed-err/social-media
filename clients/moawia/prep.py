# frames + pictures for the Champion site (arg: scratch dir with mb/ and mg/ frames)
import cv2,numpy as np,sys
from multiprocessing import Pool
S=sys.argv[1]+'/';b=lambda n:cv2.imread(S+f'mb/{n:03d}.jpg').astype(np.float32);g=lambda n:cv2.imread(S+f'mg/{n:03d}.jpg').astype(np.float32)
# Flow added a second CHAMPION on the neck that the real bottle does not have: rebuild that band from the glass above and below it
M=np.median(np.stack([b(n) for n in range(20,150,10)]),0);P=M.copy();Y0,Y1=189,243
E=lambda y:(297+(268-297)*(y-188)/54,393+(418-393)*(y-188)/54)
row=lambda y,u:cv2.remap(M[y-3:y+3].mean(0,keepdims=True).astype(np.float32),(E(y)[0]+u*(E(y)[1]-E(y)[0])).astype(np.float32)[None],np.zeros((1,len(u)),np.float32),cv2.INTER_LINEAR)[0]
mk=np.zeros(M.shape[:2],np.float32);rng=np.random.default_rng(2)
for y in range(Y0,Y1):
    l,r=E(y);xs=np.arange(int(l),int(r)+1);u=(xs-l)/(r-l);t=(y-Y0)/(Y1-Y0);P[y,xs]=row(Y0-3,u)*(1-t)+row(Y1+3,u)*t
    mk[y,xs]=np.clip(np.minimum(u,1-u)/.05,0,1)
P=cv2.GaussianBlur(P,(0,0),1.1)+rng.normal(0,1.5,M.shape[:2]+(1,));mk=cv2.GaussianBlur(mk,(0,0),1.6)[...,None]
def hero(i):
    f=b(i+22);f=f*(1-mk)+P*mk;f=255*(np.clip(f,0,255)/255)**.86
    h=cv2.cvtColor(f.astype(np.uint8),cv2.COLOR_BGR2HSV).astype(np.float32);h[...,1]=np.clip(h[...,1]*1.1,0,255);cv2.imwrite(f'site/f1/{i:03d}.jpg',cv2.cvtColor(h.astype(np.uint8),cv2.COLOR_HSV2BGR),[1,85])
plate=np.median(np.stack([g(n) for n in range(60,120,6)]),0);m=np.zeros((720,1280),np.float32);m[:90,520:]=1;m=cv2.GaussianBlur(m,(0,0),14)[...,None]
def glass(i):cv2.imwrite(f'site/f2/{i:03d}.jpg',np.clip(g(i+8)*(1-m)+plate*m,0,255).astype(np.uint8),[1,85])
def fit(src,name,w,h,cx=.5,cy=.5,z=1):
    im=cv2.imread('web/'+src);im=im[...,:3];H,W=im.shape[:2];s=max(w/W,h/H)*z;im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_LANCZOS4)
    H,W=im.shape[:2];x=int(np.clip(cx*W-w/2,0,W-w));y=int(np.clip(cy*H-h/2,0,H-h));cv2.imwrite(f'site/{name}.jpg',im[y:y+h,x:x+w],[1,87])
if __name__=='__main__':
    with Pool(4) as p:p.map(hero,range(150));p.map(glass,range(116))
    im=cv2.imread('web/champion.jpg');im=cv2.resize(im,None,fx=2,fy=2,interpolation=cv2.INTER_LANCZOS4);im=cv2.addWeighted(im,1.45,cv2.GaussianBlur(im,(0,0),1.8),-.45,0);cv2.imwrite('site/line.jpg',im,[1,88])
    fit('oranga.jpg','p-oranga',600,760,.42,.5);fit('yoghurt.jpg','p-best',600,760,.5,.5,1.0);fit('majid2.png','p-majid',600,760,.4,.72,1.15);fit('noodles.jpg','p-rich',860,760,.49,.5);fit('tea.png','p-tea',600,760,.5,.5);fit('yes1.png','p-yes',600,760,.42,.5)
    c=cv2.imread('web/champion-apple.png',-1);s=1300/c.shape[0];cv2.imwrite('site/bottle.png',cv2.resize(c,None,fx=s,fy=s,interpolation=cv2.INTER_AREA))
    l=cv2.imread('web/logo.png',-1);l=cv2.resize(l,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA);l[...,:3]=255;cv2.imwrite('site/logo-w.png',l)
    i=cv2.imread('web/champion.jpg');i=i[264:364,602:752];cv2.imwrite('site/badge.jpg',cv2.resize(i,None,fx=3,fy=3,interpolation=cv2.INTER_LANCZOS4),[1,92])
    cv2.imwrite(S+'badge.jpg',cv2.imread('site/badge.jpg'))
