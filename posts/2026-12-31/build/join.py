# Average the sub-frames (motion blur) and write one jpg per frame.
import cv2,glob,sys,os,re,numpy as np
from multiprocessing import Pool
S=sys.argv[1];O=S.rstrip('/')+'_j';os.makedirs(O,exist_ok=True)
def j(i):
    g=sorted(glob.glob(f'{S}/f{i:04d}_*.jpg'))
    if len(g)==1: os.path.exists(f'{O}/{i:04d}.jpg') and os.remove(f'{O}/{i:04d}.jpg'); os.link(g[0],f'{O}/{i:04d}.jpg');return len(g)
    if not g:return 0
    cv2.imwrite(f'{O}/{i:04d}.jpg',np.mean([cv2.imread(q).astype(np.float32) for q in g],0).round().astype(np.uint8),[1,95]);return len(g)
r=Pool(4).map(j,range(int(sys.argv[2])));print('missing',[i for i,v in enumerate(r) if v==0][:5],'blurred',sum(v>1 for v in r))
