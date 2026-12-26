# CAPO site on the SarmadaX desk reel. args: scratch dir, then frame numbers or "part/parts"
import cv2,numpy as np,sys,json
cv2.setNumThreads(1);S=sys.argv[1];W,H,DY=1080,1920,128   # DY: push the shot down to make room for the title
fr=range(int(sys.argv[2].split('/')[0]),498,int(sys.argv[2].split('/')[1])) if '/' in sys.argv[2] else map(int,sys.argv[2:])
Q=np.float32(json.load(open('reel/quads.json')));T=cv2.imread(S+'/rtext.png',-1).astype(np.float32);ta=T[...,3:]/255
y=np.arange(H,dtype=np.float32);sm=lambda a,b:(lambda k:k*k*(3-2*k))(np.clip((y-a)/(b-a),0,1))[:,None,None]
top,bot=1-sm(440,572),sm(1545,1632);fog=np.maximum(top,bot)
rd=lambda j:cv2.imread(f'{S}/rf/{j+1:03d}.jpg').astype(np.float32)
for i in fr:
    p=i*239/497;a=int(p);b=min(a+1,239);w=p-a;q=Q[a]*(1-w)+Q[b]*w
    def pose(j):return cv2.warpPerspective(rd(j),cv2.getPerspectiveTransform(Q[j],q),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    o=pose(a) if w<.02 else pose(a)*(1-w)+pose(b)*w
    c=q.mean(0);d=q-c;e=c+d*(1+1.6/np.linalg.norm(d,axis=1,keepdims=True)*1.35)
    s=cv2.imread(f'{S}/csite/s{i:04d}.jpg');s=cv2.resize(s,(1100,688),interpolation=cv2.INTER_AREA)
    site=cv2.warpPerspective(s,cv2.getPerspectiveTransform(np.float32([[0,0],[1100,0],[1100,688],[0,688]]),e.astype(np.float32)),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    m=np.zeros((H*2,W*2),np.uint8);cv2.fillConvexPoly(m,np.round(e*2*16).astype(np.int32),255,cv2.LINE_AA,4);m=cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA)[...,None].astype(np.float32)/255
    o=o*(1-m)+(np.clip(site,0,255)*.935+7)*m
    o=cv2.warpAffine(o,np.float32([[1,0,0],[0,1,DY]]),(W,H),borderMode=cv2.BORDER_REFLECT)
    z=cv2.GaussianBlur(cv2.resize(o,(135,240),interpolation=cv2.INTER_AREA),(0,0),7);z=cv2.resize(z,(W,H),interpolation=cv2.INTER_CUBIC)
    z=(z*.86+z.mean(2,keepdims=True)*.14)*(.44*top+.30*bot+.4*(1-np.clip(top+bot,0,1)))
    o=o*(1-fog)+z*fog;o=o*(1-ta)+T[...,:3]*ta
    cv2.imwrite(f'{S}/ecomp/e{i:04d}.jpg',np.clip(o,0,255).astype(np.uint8),[1,96])
