# Cut the blank screens out of the photos (alpha) so live pages can sit behind the glass.
import cv2,numpy as np
from PIL import Image
S=2160/6144
def cut(n,lo,sat,k):
    im=cv2.resize(cv2.imread(f'img/{n}.jpg'),(2160,3825),interpolation=cv2.INTER_AREA)[:3824]
    a=np.full(im.shape[:2],255,np.uint8)
    if k:
        hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV); m=((hsv[...,2]>lo)&(hsv[...,1]<sat)).astype(np.uint8)*255
        m[:900]=0; m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((7,7)))
        c,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
        h=np.zeros_like(a)
        for q in sorted(c,key=cv2.contourArea)[-k:]: cv2.drawContours(h,[cv2.convexHull(q)],-1,255,-1); print(n,cv2.boundingRect(q))
        h=cv2.dilate(h,np.ones((5,5))); h=cv2.GaussianBlur(h,(0,0),1.6); a=255-h
    Image.fromarray(np.dstack([im[...,::-1],a])).save(f'build/{n}.webp',quality=93,method=3)
cut('lab',120,90,1);cut('atm',120,90,1);cut('hand',135,60,1);cut('phones',135,60,2)
c=cv2.resize(cv2.imread('img/camel.jpg'),(1080,1913))
cv2.imwrite('build/camel.jpg',cv2.resize(c,(1084,1920)),[1,92])
b=cv2.imread('img/bottle.jpg');cv2.imwrite('build/bottle.jpg',cv2.resize(b,(1200,1495),interpolation=cv2.INTER_AREA),[1,93])
r=np.random.default_rng(3);g=r.normal(128,46,(960,1080)).clip(0,255).astype(np.uint8);cv2.imwrite('build/grain.png',g)
