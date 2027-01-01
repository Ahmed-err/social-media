# Upscale the plates, cut the flag loose and make it wave (96-frame loop) -> build/fl/NN.jpg
import cv2,numpy as np,os
from multiprocessing import Pool
W,H=2160,3824;X0,Y0,X1,Y1=216,600,2160,2400
up=lambda n:cv2.resize(cv2.imread(f'img/{n}.png'),(W,3840),interpolation=cv2.INTER_LANCZOS4)[:H]
def sharp(i):return cv2.addWeighted(i,1.35,cv2.GaussianBlur(i,(0,0),2.2),-.35,0)
im=sharp(up('flag'))
P=np.array([(95,233),(200,262),(330,305),(450,350),(560,385),(650,411),(654,505),(643,565),(667,625),(674,665),(690,712),(687,760),(560,718),(440,690),(300,658),(200,628),(90,614),(104,420)])*3
c=im[Y0:Y1,X0:X1];p=(P-[X0,Y0]).astype(np.int32)
t=np.zeros(c.shape[:2],np.uint8);cv2.fillPoly(t,[p],1)
s=cv2.resize(c,None,fx=.4,fy=.4);ts=cv2.resize(t,(s.shape[1],s.shape[0]),interpolation=0)
m=np.where(cv2.dilate(ts,np.ones((15,15)))>0,2,0).astype(np.uint8);m[ts>0]=3;m[cv2.erode(ts,np.ones((21,21)))>0]=1
cv2.grabCut(s,m,None,np.zeros((1,65)),np.zeros((1,65)),5,cv2.GC_INIT_WITH_MASK)
a=((m==1)|(m==3)).astype(np.uint8)
gy,gx=np.mgrid[0:s.shape[0],0:s.shape[1]];py=(gy/.4+Y0)/3;px=(gx/.4+X0)/3;a[(py>560+(px-92)*.19)&(s[...,2]>s[...,1]*1.02)&(s[...,2]>120)]=0;a=cv2.morphologyEx(a,cv2.MORPH_CLOSE,np.ones((9,9)));a=cv2.morphologyEx(a,cv2.MORPH_OPEN,np.ones((9,9)))
a=cv2.resize(a*255,(c.shape[1],c.shape[0]),interpolation=cv2.INTER_CUBIC);a=cv2.GaussianBlur(a,(0,0),2)
# sky behind the flag
q=cv2.resize(c,None,fx=.25,fy=.25);ms=cv2.dilate(cv2.resize(a,(q.shape[1],q.shape[0])),np.ones((9,9)))
bg=cv2.inpaint(q,(ms>12).astype(np.uint8),9,cv2.INPAINT_TELEA);bg=cv2.resize(bg,(c.shape[1],c.shape[0]),interpolation=cv2.INTER_CUBIC)
k=cv2.GaussianBlur(cv2.dilate(a,np.ones((15,15))),(0,0),5)[...,None]/255.;bg=(c*(1-k)+bg*k)
fg=c.astype(np.float32);al=a.astype(np.float32)/255
yy,xx=np.mgrid[0:c.shape[0],0:c.shape[1]].astype(np.float32)
u=np.clip((xx-(285-X0))/1780,0,1);N=96
def fr(i):
    w=2*np.pi*i/N;v=(yy-.33*xx)/900
    f1=7.2*u-2*w+v*.9;f2=12.5*u-3*w+v*1.7+1;f3=4.1*u-w-v*1.2
    A=u**.75
    dy=A*(30*np.sin(f1)+11*np.sin(f2)+16*np.sin(f3));dx=A*(12*np.sin(f1+1.2)+7*np.sin(f3+.6))
    sh=1+A*(.15*np.cos(f1)+.07*np.cos(f2))
    g=cv2.remap(fg,xx-dx,yy-dy,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)*sh[...,None];al2=np.clip(cv2.remap(al,xx-dx,yy-dy,cv2.INTER_LINEAR),0,1)[...,None]
    o=bg*(1-al2)+np.clip(g,0,255)*al2
    cv2.imwrite(f'build/fl/{i:02d}.jpg',o.clip(0,255).astype(np.uint8),[1,91])
if __name__=='__main__':
    os.makedirs('build/fl',exist_ok=True);cv2.imwrite('build/flag.jpg',im,[1,91])
    for n in('board','ramac'):cv2.imwrite(f'build/{n}.jpg',sharp(up(n)),[1,91])
    Pool(4).map(fr,range(N))
    S='/tmp/claude-0/s/922289675591/scratchpad/'
    o=[cv2.resize(cv2.imread(f'build/fl/{i:02d}.jpg'),None,fx=.36,fy=.36) for i in(0,24,48)];cv2.imwrite(S+'fl.jpg',np.hstack(o))
