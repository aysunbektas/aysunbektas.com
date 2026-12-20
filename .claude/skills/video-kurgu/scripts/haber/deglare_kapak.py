import numpy as np,cv2,sys
src,out=sys.argv[1],sys.argv[2]; k=float(sys.argv[3])
im=cv2.imread(src)
y0,y1,x0,x1=585,655,480,660
R=im[y0:y1,x0:x1].astype(np.float32)
d=R[...,0]-R[...,2]
core=(d>0).astype(np.uint8)
n,lab,st,_=cv2.connectedComponentsWithStats(core)
mm=np.zeros_like(core)
for i in range(1,n):
    if st[i,4]>=100: mm[lab==i]=1
md=cv2.dilate(mm,np.ones((7,7),np.uint8))
ring=cv2.dilate(md,np.ones((11,11),np.uint8)).astype(bool)&~md.astype(bool)
# step1: luminance excess removal, per pixel, using L channel
lab_=cv2.cvtColor(np.clip(R,0,255).astype(np.uint8),cv2.COLOR_BGR2LAB).astype(np.float32)
L=lab_[...,0]
# excess brightness: alpha from blueness
dbg=np.median(d[ring]); a=np.clip((d-dbg+6)/ (np.percentile(d[mm>0],70)-dbg),0,1)
a=cv2.GaussianBlur(a*md,(0,0),1.0)
Lbg=np.median(L[ring]); Lg=np.median(L[mm>0])
L2=L - k*a*(Lg-Lbg)
# veil contrast restore around local mean
loc=cv2.GaussianBlur(L2,(0,0),3)
L2=loc+(L2-loc)*(1+0.8*a)
# chroma: inpaint a,b from surroundings
sm=cv2.GaussianBlur(md.astype(np.float32),(0,0),1.2)
ab=lab_[...,1:].copy()
for c in range(2):
    ch=ab[...,c].astype(np.uint8)
    ab[...,c]=cv2.inpaint(ch,md,7,cv2.INPAINT_TELEA).astype(np.float32)*sm+ab[...,c]*(1-sm)
new=np.dstack([np.clip(L2,0,255),ab]).astype(np.uint8)
Rn=cv2.cvtColor(new,cv2.COLOR_LAB2BGR)
im2=im.copy();im2[y0:y1,x0:x1]=Rn
cv2.imwrite(out,im2,[cv2.IMWRITE_JPEG_QUALITY,97])
c=im2[560:700,400:700];cv2.imwrite('cmp3.png',cv2.resize(c,(1200,560),interpolation=cv2.INTER_LANCZOS4))
print(dbg,Lbg,Lg)
