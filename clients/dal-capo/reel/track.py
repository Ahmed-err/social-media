# inner screen corners of the monitor in every frame: fit the dark-bezel -> screen edge on each side, then smooth over time
import cv2,numpy as np,json,sys
S=sys.argv[1];N=240
A=np.float32([[88,438],[1016,442],[999,1029],[95,1002]]);B=np.float32([[98,438],[1043,436],[1031,1058],[101,1026]])
def side(G,p,q,c):
    d=(q-p)/np.linalg.norm(q-p);n=np.float32([-d[1],d[0]]);n=n if np.dot(c-(p+q)/2,n)>0 else -n
    s=np.linspace(.05,.95,160,dtype=np.float32);u=np.arange(-20,20.1,.5,dtype=np.float32);P=p+s[:,None]*(q-p)
    X=P[:,None]+u[None,:,None]*n;V=cv2.remap(G,X[...,0].astype(np.float32),X[...,1].astype(np.float32),cv2.INTER_LINEAR)
    pts=[]
    for i in range(len(s)):
        v=V[i];k=v.argmin();hi=v[k:k+26].max()
        if v[k]>45 or hi-v[k]<70:continue
        e=k+np.argmax(v[k:]>(v[k]+hi)/2);t=(v[k]+hi)/2;f=(t-v[e-1])/(v[e]-v[e-1]+1e-6);pts.append(P[i]+(u[e-1]+.5*f)*n)
    P=np.float32(pts)
    for _ in range(4):
        vx,vy,x,y=cv2.fitLine(P,cv2.DIST_HUBER,0,.01,.01).ravel();r=np.abs((P[:,0]-x)*vy-(P[:,1]-y)*vx);k=r<max(.8,2*np.median(r))
        if k.sum()>30:P=P[k]
    return (vx,vy,x,y),len(P)
def cross(a,b):
    M=np.array([[a[0],-b[0]],[a[1],-b[1]]]);t=np.linalg.solve(M,[b[2]-a[2],b[3]-a[3]]);return [a[2]+t[0]*a[0],a[3]+t[0]*a[1]]
Q=[];mn=999
for i in range(N):
    G=cv2.GaussianBlur(cv2.cvtColor(cv2.imread(f'{S}/rf/{i+1:03d}.jpg'),cv2.COLOR_BGR2GRAY),(3,3),0).astype(np.float32);q=A+(B-A)*i/(N-1)
    if Q:q=np.float32(Q[-1])
    c=q.mean(0);L=[]
    for j in range(4):l,k=side(G,q[j],q[(j+1)%4],c);L.append(l);mn=min(mn,k)
    Q.append([cross(L[3],L[0]),cross(L[0],L[1]),cross(L[1],L[2]),cross(L[2],L[3])])
Q=np.array(Q);F=np.zeros_like(Q)
g=np.exp(-np.arange(-7,8)**2/(2*2.4**2));g/=g.sum()
for a in range(4):
    for b in range(2):   # median kills bad fits, a short gaussian removes jitter without lagging the camera
        v=np.pad(Q[:,a,b],4,mode='edge');v=np.median(np.stack([v[i:i+N] for i in range(9)]),0);e=2*v[0]-v[1:8][::-1];f=2*v[-1]-v[-8:-1][::-1];F[:,a,b]=np.convolve(np.r_[e,v,f],g,'valid')
print('min pts',mn,'residual median/95%/max',*np.round(np.percentile(np.abs(F-Q),[50,95,100]),2));print('step per frame max',np.abs(np.diff(F,axis=0)).max().round(2));print(F[0].round(1).tolist(),F[-1].round(1).tolist());json.dump(F.tolist(),open('reel/quads.json','w'))
