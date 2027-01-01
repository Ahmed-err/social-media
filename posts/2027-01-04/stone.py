# Sandstone wall with the glyphs really carved into a height map, lit by a moving torch -> build/st_<name>/NNN.jpg
import cv2,numpy as np,os,sys
from multiprocessing import Pool
W,H=1400,2490
def noise(b,seed,asp=1.0):
    r=np.random.default_rng(seed);f=np.fft.rfft2(r.standard_normal((H,W)).astype(np.float32));fy=np.fft.fftfreq(H)[:,None]*asp;fx=np.fft.rfftfreq(W)[None];k=np.sqrt(fx*fx+fy*fy);k[0,0]=1;o=np.fft.irfft2(f*k**-b,(H,W));return((o-o.mean())/o.std()).astype(np.float32)
def base():
    big=noise(1.9,1);mid=noise(1.35,2,1.6);fine=noise(.55,3);bed=noise(1.7,4,7.0)
    pits=np.clip(noise(1.05,5)-1.55,0,1.2);cr=np.abs(noise(1.75,6));crack=np.clip(1-cr/.018,0,1)*(noise(1.9,7)>.55);crack=cv2.GaussianBlur(crack.astype(np.float32),(0,0),1.3)
    h=big*9+mid*2.2+fine*.42+bed*3-pits*9-crack*13
    alb=np.clip(.62+.05*big+.045*bed+.03*mid+.012*fine-.12*crack-.05*pits,.2,1)
    return h,alb
def build(n):
    h,alb=base();m=cv2.imread(f'img/g_{n}.png',0).astype(np.float32)/255
    wob=noise(1.4,9)*2.0;yy,xx=np.mgrid[0:H,0:W].astype(np.float32);m=cv2.remap(m,xx+wob,yy+noise(1.4,10)*2,cv2.INTER_LINEAR)
    d=cv2.distanceTransform((m>.5).astype(np.uint8),cv2.DIST_L2,5);cut=np.clip(d/7.5,0,1);cut=cv2.GaussianBlur(cut*.55+.45*cv2.GaussianBlur(m,(0,0),1.5),(0,0),1.1)
    wear=np.clip(.86+.16*noise(1.6,12),.45,1.05);h2=h-cut*34*wear
    gx=cv2.Sobel(h2,cv2.CV_32F,1,0,ksize=3)/8;gy=cv2.Sobel(h2,cv2.CV_32F,0,1,ksize=3)/8
    ao=np.clip(1-(cv2.GaussianBlur(h2,(0,0),9)-h2)/34,.3,1.12)
    np.savez('/tmp/claude-0/s/922289675591/scratchpad/st_%s.npz'%n,gx=gx,gy=gy,alb=alb*(1-.25*cut),ao=ao,h=h2)
G={}
def light(a):
    n,i,*q_,out=a;lx,ly,lz,pw,amb=map(float,q_)
    if n not in G:
        q=np.load('/tmp/claude-0/s/922289675591/scratchpad/st_%s.npz'%n);G[n]={k:q[k] for k in q.files}
    g=G[n];yy,xx=np.mgrid[0:H,0:W].astype(np.float32);dx,dy=lx-xx,ly-yy;r=np.sqrt(dx*dx+dy*dy+lz*lz)
    k=1.15;nx,ny=-g['gx']*k,-g['gy']*k;nl=(nx*dx+ny*dy+lz)/r/np.sqrt(nx*nx+ny*ny+1)
    # cheap cast shadow: compare with the height a few px toward the light
    ux,uy=dx/r,dy/r;sh=np.zeros_like(r)
    for s in(6,12,20):hh=cv2.remap(g['h'],xx+ux*s,yy+uy*s,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);sh=np.maximum(sh,hh-g['h']-s*(lz/r)*.9)
    sh=1-.72*np.clip(cv2.GaussianBlur(sh,(0,0),1.2)/6,0,1)
    L=np.clip(nl,0,1)*sh*pw*(620/r)**1.5
    col=np.array([.27,.56,1.0],np.float32);cool=np.array([.40,.40,.42],np.float32)
    o=(g['alb']*g['ao'])[...,None]*(L[...,None]*col*1.75+amb*cool);o=1-np.exp(-o*1.3)
    cv2.imwrite(out,(np.clip(o,0,1)**(1/1.9)*255).astype(np.uint8),[1,92])
if __name__=='__main__':
    for n in('hook','all','sudan'):build(n)
    J=[];io=lambda x:(lambda x:x*x*(3-2*x))(min(1,max(0,x)))
    P={'hook':lambda u:(1750-1500*io(u*1.05),1500-700*np.sin(u*2.6),330+120*u),'all':lambda u:(200+1000*io(u),700+900*io(u),460),'sudan':lambda u:(1650-1500*io(u*1.15),830+160*np.sin(u*3),350+60*u)}
    for n in P:
        os.makedirs(f'build/st_{n}',exist_ok=True)
        for i in range(150):
            u=i/149;x,y,z=P[n](u);fl=1+.05*np.sin(i*.9)+.035*np.sin(i*2.3+1)+.03*np.sin(i*.37);J.append((n,i,x+6*np.sin(i*1.1),y+5*np.sin(i*.8),z,(1.28 if n!='all' else 1.35)*fl*(min(1,.25+i/14) if n=='hook' else 1),.075,f'build/st_{n}/{i:03d}.jpg'))
    with Pool(4) as q:q.map(light,J,chunksize=10)
