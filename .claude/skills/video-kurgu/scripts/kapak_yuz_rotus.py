"""Kapak için hafif yüz rötuşu: yüz maskesi (mediapipe), göz/kaş/dudak hariç; doku korunarak yumuşatma, göz altı aydınlatma, parlama azaltma."""
import cv2, numpy as np, mediapipe as mp, sys
from mediapipe.tasks import python as mpt
from mediapipe.tasks.python import vision as V
A='/tmp/claude-0/s/797914534803/scratchpad/ai/'
FL=V.FaceLandmarker.create_from_options(V.FaceLandmarkerOptions(base_options=mpt.BaseOptions(model_asset_path=A+'models/face_landmarker.task'),num_faces=1))
OVAL=[10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]
LEYE=[33,246,161,160,159,158,157,173,133,155,154,153,145,144,163,7]; REYE=[263,466,388,387,386,385,384,398,362,382,381,380,374,373,390,249]
LBROW=[70,63,105,66,107,55,65,52,53,46]; RBROW=[300,293,334,296,336,285,295,282,283,276]
LIPS=[61,185,40,39,37,0,267,269,270,409,291,375,321,405,314,17,84,181,91,146]
NOSTR=[]
LUND=[226,31,228,229,230,231,232,233,244,128,121,120,119,118,117,111,35]   # göz altı
RUND=[446,261,448,449,450,451,452,453,464,357,350,349,348,347,346,340,265]
def poly(m,L,idx,W,H,val,dil=0):
    pts=np.array([(L[i].x*W,L[i].y*H) for i in idx],np.int32); cv2.fillPoly(m,[cv2.convexHull(pts)],val)
def run(src,dst,S=0.55,TEX=0.45,UE=0.07,SH=0.5):
    f=cv2.imread(src); H,W=f.shape[:2]
    L=FL.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(f,cv2.COLOR_BGR2RGB))).face_landmarks[0]
    m=np.zeros((H,W),np.uint8); poly(m,L,OVAL,W,H,255)
    ex=np.zeros((H,W),np.uint8)
    for idx in (LEYE,REYE,LBROW,RBROW,LIPS): poly(ex,L,idx,W,H,255)
    ex=cv2.dilate(ex,np.ones((15,15),np.uint8))
    m=cv2.subtract(m,ex); m=cv2.GaussianBlur(m,(0,0),9).astype(np.float32)/255
    # ten tonu dışını (saç) hariç tut
    ycc=cv2.cvtColor(f,cv2.COLOR_BGR2YCrCb); sk=cv2.inRange(ycc,(50,130,80),(255,180,135)); sk=cv2.GaussianBlur(sk,(0,0),5).astype(np.float32)/255
    m*=sk
    ff=f.astype(np.float32)
    low=cv2.bilateralFilter(f,0,28,9).astype(np.float32); low=cv2.GaussianBlur(low,(0,0),2.2)
    hp=ff-cv2.GaussianBlur(ff,(0,0),1.2)      # ince doku (gözenek)
    sm=low+hp*TEX
    out=ff*(1-m[...,None]*S)+sm*(m[...,None]*S)
    u=np.zeros((H,W),np.uint8); poly(u,L,LUND,W,H,255); poly(u,L,RUND,W,H,255); u=cv2.GaussianBlur(u,(0,0),12).astype(np.float32)/255
    out=out*(1+u[...,None]*UE)
    Lm=out.mean(2); hi=np.clip((Lm-185)/50,0,1)*m*SH; out=out*(1-hi[...,None]*0.08)
    cv2.imwrite(dst,np.clip(out,0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,97])
    print(dst)
if __name__=='__main__':
    for i in (1,2,5): run(A+f'kapak/p2_aday2_{i}.jpg',A+f'kapak/p2_aday2_{i}_rt.jpg')
