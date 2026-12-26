# put the rendered site inside the tracked green screen, 1440x810 output (args: scratch dir, part, parts)
import cv2,numpy as np,json,sys
S,k,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);Q=np.array(json.load(open(S+'/quads.json')),np.float32);Z=1.125
for i in range(k,498,n):
    j=min(i,len(Q)-1);L=cv2.resize(cv2.imread(f'{S}/lap/l{j+1:04d}.png'),(1440,810),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
    s=cv2.resize(cv2.imread(f'{S}/csite/s{i:04d}.jpg'),(860,538),interpolation=cv2.INTER_AREA)
    q=(Q[j]+.5)*Z-.5;c=q.mean(0);q=c+(q-c)*1.012;h,w=s.shape[:2]
    W=cv2.warpPerspective(s,cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),q),(1440,810),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    b,g,r=cv2.split(L);p=np.zeros((810,1440),np.uint8);cv2.fillConvexPoly(p,q.round().astype(np.int32),1)
    a=cv2.GaussianBlur(np.clip((g-np.maximum(r,b))/60*1.6,0,1)*p,(3,3),0)[...,None]
    L[...,1]=np.minimum(g,np.maximum(r,b)*1.02+4)
    cv2.imwrite(f'{S}/ccomp/c{i:04d}.jpg',np.clip(L*(1-a)+np.clip(W,0,255)*.97*a,0,255).astype(np.uint8),[1,96])
