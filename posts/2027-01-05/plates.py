# Desk plate: lift the blue and yellow crayons out as sprites and patch the wood under them.
import cv2,numpy as np
from PIL import Image
im=cv2.imread('img/desk.jpg');print(im.shape);S=1.875
def box(a,b,c,d):return slice(b,d),slice(a,c)
out=im.copy()
for n,(x0,y0,x1,y1),poly in(('blue',(195,765,400,905),[(222,862),(348,783),(372,788),(374,806),(245,884),(226,882)]),('yellow',(450,795,700,910),[(472,826),(500,814),(672,856),(674,876),(660,890),(484,846)])):
    c=im[y0:y1,x0:x1];c4=cv2.resize(c,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC);p=((np.array(poly)-[x0,y0])*4).astype(np.int32)
    t=np.zeros(c4.shape[:2],np.uint8);cv2.fillPoly(t,[p],1);m=np.zeros_like(t);m[cv2.dilate(t,np.ones((15,15)))>0]=2;m[t>0]=3;m[cv2.erode(t,np.ones((29,29)))>0]=1
    cv2.grabCut(c4,m,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK);a=((m==1)|(m==3)).astype(np.uint8)*255;a=cv2.morphologyEx(a,cv2.MORPH_OPEN,np.ones((15,15)));a=cv2.morphologyEx(a,cv2.MORPH_CLOSE,np.ones((25,25)))
    q,_=cv2.findContours(a,0,1);k=max(q,key=cv2.contourArea);a[:]=0;cv2.drawContours(a,[k],-1,255,-1);(cx,cy),(w,h),_=cv2.minAreaRect(k);vx,vy,_,_=cv2.fitLine(k,cv2.DIST_L2,0,.01,.01).ravel();ang=np.degrees(np.arctan2(vy,vx))
    a=cv2.GaussianBlur(cv2.erode(a,np.ones((5,5))),(0,0),2);rgba=np.dstack([c4,a]);L=int(max(w,h)+60);M=cv2.getRotationMatrix2D((cx,cy),ang,1);M[:,2]+=[L/2-cx,L/2-cy];r=cv2.warpAffine(rgba,M,(L,L),flags=cv2.INTER_CUBIC);ys,xs=np.where(r[...,3]>40);r=r[ys.min():ys.max()+1,xs.min():xs.max()+1]
    Image.fromarray(r[...,[2,1,0,3]]).save(f'build/{n}.png');print(n,r.shape,ang)
    # wood patch from further down the table
    full=np.zeros(im.shape[:2],np.uint8);cv2.fillPoly(full,[np.array(poly)],255);full=cv2.dilate(full,np.ones((23,23)));full[y1-8:]=0
    h_,w_=y1-y0,x1-x0;sx,sy=(395,655) if n=='blue' else (380,650);src=im[sy:sy+h_,sx:sx+w_].copy();mm=full[y0:y1,x0:x1]
    out=cv2.seamlessClone(src,out,mm,((lambda b:(x0+b[0]+b[2]//2,y0+b[1]+b[3]//2))(cv2.boundingRect(mm))),cv2.NORMAL_CLONE)
up=lambda i:cv2.addWeighted(u:=cv2.resize(i,(2160,3840),interpolation=cv2.INTER_LANCZOS4)[:3824],1.35,cv2.GaussianBlur(u,(0,0),2.2),-.35,0)
cv2.imwrite('build/desk.jpg',up(im),[1,91]);cv2.imwrite('build/desk0.jpg',up(out),[1,91])
b=np.full((420,1100,3),90,np.uint8)
for i,n in enumerate(('blue','yellow')):
    r=np.array(Image.open(f'build/{n}.png'));h,w=r.shape[:2];a=r[...,3:]/255;b[20+i*190:20+i*190+h,20:20+w]=(b[20+i*190:20+i*190+h,20:20+w]*(1-a)+r[...,2::-1]*a)
o=cv2.resize(out[560:960],(1100,int(400*1100/1152)));cv2.imwrite('/tmp/claude-0/s/922289675591/scratchpad/cr.jpg',np.vstack([b,o]))
