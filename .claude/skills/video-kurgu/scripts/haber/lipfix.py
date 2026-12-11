# Dudak rötuşu: çatlak/doku yumuşatma (frekans ayrımı), iç ağız/dişlere dokunmaz.
# Sadece Aysun'un sahnesinde (üst şerit bordo duvar) uygulanır; tam ekran B-roll'daki yüzlere dokunmaz.
import cv2, numpy as np, subprocess, sys, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
src,dst=sys.argv[1],sys.argv[2]; TEST=sys.argv[3:]  # test: zaman listesi -> png
opt=vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path='/home/user/work/face_landmarker.task'),running_mode=vision.RunningMode.VIDEO,num_faces=1)
lm=vision.FaceLandmarker.create_from_options(opt)
OUTER=[61,146,91,181,84,17,314,405,321,375,291,409,270,269,267,0,37,39,40,185]
INNER=[78,95,88,178,87,14,317,402,318,324,308,415,310,311,312,13,82,81,80,191]
cap=cv2.VideoCapture(src); W,H=int(cap.get(3)),int(cap.get(4)); fps=cap.get(5)
REF=None
def is_her(f):
    top=cv2.cvtColor(cv2.resize(f[:H//10],(64,16)),cv2.COLOR_BGR2LAB).reshape(-1,3).mean(0)
    return np.linalg.norm(top-np.array([95,150,140]))<28, top
def fix(f,L):
    P=lambda idx: np.array([[L[i].x*W,L[i].y*H] for i in idx],np.int32)
    po,pi=P(OUTER),P(INNER)
    x0,y0=np.maximum(po.min(0)-30,0); x1,y1=np.minimum(po.max(0)+30,[W,H])
    m=np.zeros((y1-y0,x1-x0),np.uint8); cv2.fillPoly(m,[po-[x0,y0]],255)
    mi=np.zeros_like(m); cv2.fillPoly(mi,[pi-[x0,y0]],255); mi=cv2.dilate(mi,np.ones((7,7),np.uint8))
    m=cv2.erode(m,np.ones((3,3),np.uint8)); m[mi>0]=0
    m=cv2.GaussianBlur(m,(0,0),4).astype(np.float32)/255*0.9
    roi=f[y0:y1,x0:x1].astype(np.float32)
    lo=cv2.bilateralFilter(roi,0,18,5); lo=cv2.GaussianBlur(lo,(0,0),2.2)
    hi=roi-cv2.GaussianBlur(roi,(0,0),2.2)
    res=lo+hi*0.25
    f[y0:y1,x0:x1]=np.clip(roi*(1-m[...,None])+res*m[...,None],0,255).astype(np.uint8)
if TEST:
    for t in TEST:
        cap.set(cv2.CAP_PROP_POS_MSEC,float(t)*1000); ok,f=cap.read()
        sm=cv2.resize(f,(W//2,H//2)); r=lm.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(sm,cv2.COLOR_BGR2RGB)),int(float(t)*1000))
        her,top=is_her(f); g=f.copy()
        if r.face_landmarks and her: fix(g,r.face_landmarks[0])
        print(t,her,top.round())
        cv2.imwrite(f'{dst}_{t}.png',np.hstack([f[850:1110,540:900],g[850:1110,540:900]]))
    sys.exit()
p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-i',src,'-map','0:v','-map','1:a','-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',dst],stdin=subprocess.PIPE)
n=0; k=0
while True:
    ok,f=cap.read()
    if not ok: break
    her,_=is_her(f)
    if her:
        sm=cv2.resize(f,(W//2,H//2))
        r=lm.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(sm,cv2.COLOR_BGR2RGB)),int(n*1000/fps))
        if r.face_landmarks: fix(f,r.face_landmarks[0]); k+=1
    p.stdin.write(f.tobytes()); n+=1
p.stdin.close(); p.wait(); print('kare',n,'rötuş',k)
