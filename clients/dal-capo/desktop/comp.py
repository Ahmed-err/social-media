# site on the real-desk monitor. args: scratch dir, then frame numbers or "part/parts"
import cv2,numpy as np,sys
cv2.setNumThreads(1);S=sys.argv[1];K=1.5;W=int(1080*K);k=W/6144
fr=range(int(sys.argv[2].split('/')[0]),498,int(sys.argv[2].split('/')[1])) if '/' in sys.argv[2] else map(int,sys.argv[2:])
src=cv2.imread('desktop/desk-src.jpg',cv2.IMREAD_REDUCED_COLOR_2);D=cv2.resize(src,(W,round(src.shape[0]*W/src.shape[1])),interpolation=cv2.INTER_AREA).astype(np.float32);H=D.shape[0]
def over(d,s,x,y):
    h,w=s.shape[:2];r=d[y:y+h,x:x+w];a=s[...,3:]/255;r[:]=r*(1-a)+s[...,:3]*a
def prop(f,h,x,base,rot=0,flip=False):   # real cutouts, warmed to the room light, with a contact shadow falling away from the window
    s=cv2.imread(f,-1).astype(np.float32);s=s[:,::-1].copy() if flip else s;p=int(max(s.shape)*.2);s=cv2.copyMakeBorder(s,p,p,p,p,cv2.BORDER_CONSTANT,value=(0,0,0,0))
    if rot:s=cv2.warpAffine(s,cv2.getRotationMatrix2D((s.shape[1]/2,s.shape[0]/2),rot,1),s.shape[1::-1])
    al=np.where(s[...,3]>90);s=s[al[0].min():al[0].max()+1,al[1].min():al[1].max()+1];z=h*K/s.shape[0];s=cv2.resize(s,None,fx=z,fy=z,interpolation=cv2.INTER_AREA)
    hh,w=s.shape[:2];s[...,:3]*=np.float32([.80,.88,.94])*np.linspace(1.04,.80,w)[None,:,None];X,Y=int(x*K),int(base*K)
    m=np.zeros(D.shape[:2],np.float32);cv2.ellipse(m,(X+int(w*.62),Y-4),(int(w*.78),int(11*K)),-3,0,360,.55,-1);m=cv2.GaussianBlur(m,(0,0),9)
    n=np.zeros_like(m);cv2.ellipse(n,(X+w//2,Y-3),(int(w*.46),int(5*K)),0,0,360,.6,-1);m=np.maximum(m,cv2.GaussianBlur(n,(0,0),3));D[:]=D*(1-m[...,None]);over(D,s,X,Y-hh)
prop('site/rayeb.png',262,96,1486);prop('site/s-whole.png',78,214,1492,-100);prop('site/s-half.png',62,288,1500,-60)
q=np.float32([[600,3632],[5541,3632],[5541,6437],[594,6437]])*k;x0,y0=np.floor(q.min(0)).astype(int);x1,y1=np.ceil(q.max(0)).astype(int)
b,g,r=cv2.split(D[y0-14:y1+14,x0-14:x1+14]);D[y0-14:y1+14,x0-14:x1+14,1]=np.minimum(g,np.maximum(r,b)*1.03)   # green spill on the bezel
mk=np.zeros((H,W),np.uint8);cv2.fillConvexPoly(mk,np.round(q*16).astype(np.int32),255,cv2.LINE_AA,4);mk=mk[y0:y1,x0:x1,None].astype(np.float32)/255
gw,gh=x1-x0,y1-y0;gy,gx=np.mgrid[0:gh,0:gw].astype(np.float32);gl=np.clip(1-(gx/gw*1.5+gy/gh*.9),0,1)[...,None]*13+2.5   # faint window light on the glass
yy=np.arange(H,dtype=np.float32);fall=np.clip(1-(yy-y1)/(330*K),0,1)**1.6*np.clip((yy-1238*K)/(46*K),0,1);T=cv2.imread(S+'/text.png',-1).astype(np.float32);ta=T[...,3:]/255
for i in fr:
    s=cv2.resize(cv2.imread(f'{S}/wsite/s{i:04d}.jpg'),(gw,gh),interpolation=cv2.INTER_AREA).astype(np.float32);o=D.copy()
    c=cv2.resize(cv2.blur(cv2.resize(s[gh//2:],(24,8),interpolation=cv2.INTER_AREA),(9,5)).mean(0,keepdims=True),(W,1),interpolation=cv2.INTER_CUBIC)
    ya=y1+8;yb=min(H,ya+int(330*K));L=o[ya:yb];L+=L*(c-95)/255*fall[ya:yb,None,None]*.42                        # screen colour spills on stand, keys and wood
    p=o[y0:y1,x0:x1];p[:]=p*(1-mk)+(s*.965+gl)*mk
    t=i/497;e=t*t*(3-2*t);z=(1.085+.085*e)/K;a=i/30;cx=540+1.6*np.sin(a*.9)+.8*np.sin(a*2.1);cy=905+1.4*np.sin(a*.7+1)+.7*np.sin(a*1.9)
    f=cv2.warpAffine(cv2.GaussianBlur(o,(0,0),.5),np.float32([[z,0,cx-540*K*z],[0,z,cy-885*K*z]]),(1080,1920),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    cv2.imwrite(f'{S}/dcomp/d{i:04d}.jpg',np.clip(f*(1-ta)+T[...,:3]*ta,0,255).astype(np.uint8),[1,96])
