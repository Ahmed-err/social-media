# lift three real banknotes out of the vault photo so they can fly at the camera
import cv2,numpy as np
from PIL import Image
im=cv2.imread('../img/vault.jpg');k=6144/450
P={'n0':[(0,615),(52,562),(150,680),(96,748),(8,668)],'n1':[(338,660),(420,600),(450,612),(450,650),(392,714),(338,684)],'n2':[(0,480),(92,408),(107,430),(40,502),(0,512)],'n3':[(262,600),(328,556),(340,574),(275,624)]}
for n,p in P.items():
    p=(np.array(p)*k).astype(int);x0,y0=np.maximum(p.min(0)-60,0);x1,y1=np.minimum(p.max(0)+60,[6144,10880]);c=im[y0:y1,x0:x1];s=700/max(c.shape[:2]);c=cv2.resize(c,None,fx=s,fy=s,interpolation=3)
    m=np.full(c.shape[:2],2,np.uint8);poly=((p-[x0,y0])*s).astype(np.int32);t=np.zeros(c.shape[:2],np.uint8);cv2.fillPoly(t,[poly],1);m[:]=0;m[cv2.dilate(t,np.ones((25,25)))>0]=2;m[t>0]=3;m[cv2.erode(t,np.ones((75,75)))>0]=1
    cv2.grabCut(c,m,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK)
    a=((m==1)|(m==3)).astype(np.uint8)*255;a=cv2.morphologyEx(a,cv2.MORPH_CLOSE,np.ones((15,15)));a=cv2.morphologyEx(a,cv2.MORPH_OPEN,np.ones((15,15)))
    q,_=cv2.findContours(a,0,1);a[:]=0;cv2.drawContours(a,[max(q,key=cv2.contourArea)],-1,255,-1);a=cv2.GaussianBlur(cv2.erode(a,np.ones((5,5))),(0,0),2)
    Image.fromarray(np.dstack([c[...,::-1],a])).save(n+'.webp',quality=90);print(n,c.shape,(a>128).mean())
bg=Image.new('RGB',(1500,720),(30,60,110));x=0
for n in P:
    i=Image.open(n+'.webp').resize((370,int(370*Image.open(n+'.webp').height/Image.open(n+'.webp').width)));bg.paste(i,(x,20),i);x+=375
bg.save('/tmp/claude-0/s/922289675591/scratchpad/notes.jpg')
