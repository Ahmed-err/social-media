import cv2,numpy as np
from PIL import Image
im=cv2.resize(cv2.imread('img/desk.jpg'),(2160,3825),interpolation=3)[:3824]
h=cv2.cvtColor(im,cv2.COLOR_BGR2HSV);m=((h[...,2]>135)&(h[...,1]<70)).astype(np.uint8)*255;m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((9,9)));c,_=cv2.findContours(m,0,1)
a=np.zeros(im.shape[:2],np.uint8);cv2.drawContours(a,[cv2.convexHull(max(c,key=cv2.contourArea))],-1,255,-1);a=cv2.GaussianBlur(cv2.dilate(a,np.ones((5,5))),(0,0),1.6)
Image.fromarray(np.dstack([im[...,::-1],255-a])).save('build/desk.webp',quality=93,method=3)
for n in('mouse','three','vault'):cv2.imwrite(f'build/{n}.jpg',cv2.resize(cv2.imread(f'img/{n}.jpg'),(2160,3824),interpolation=3),[1,90])
