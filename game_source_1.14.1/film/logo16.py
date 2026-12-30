# ขยายโลโก้สี่เหลี่ยมจัตุรัสเป็น 16:9 โดยไม่ตัดหรือยืดภาพ
import cv2,numpy as np
a=cv2.imread('/mnt/user-data/uploads/f74fe246-image.jpg').astype(np.float32);a=cv2.resize(a,(1080,1080),interpolation=cv2.INTER_LANCZOS4)
W=1920;x0=(W-1080)//2
def col(s):c=np.median(s,1);return cv2.GaussianBlur(c[:,None,:],(1,0+201),60)
L,R=col(a[:,:60]),col(a[:,-60:]);t=np.linspace(0,1,W)[None,:,None];bg=L*(1-t)+R*t
o=bg.copy();m=np.clip(np.minimum(np.arange(1080),np.arange(1080)[::-1])/210,0,1);m=(m*m*(3-2*m))[None,:,None]
o[:,x0:x0+1080]=a*m+o[:,x0:x0+1080]*(1-m);o+=np.random.default_rng(1).normal(0,.7,o.shape)
cv2.imwrite('/home/claude/work/film/logo.png',o.clip(0,255).astype(np.uint8))
