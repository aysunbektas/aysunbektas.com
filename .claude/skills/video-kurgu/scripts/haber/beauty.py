# Dudak çatlağı yumuşatma + kesimsiz hafif arka plan derinliği
# Kişi kesilmez: yüzü merkez alan geniş elips tamamen net, kenarlara doğru çok hafif yumuşama (sigma 4)
import cv2, numpy as np, subprocess, sys, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
src,dst=sys.argv[1],sys.argv[2]
opt=vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path='/home/user/work/face_landmarker.task'),running_mode=vision.RunningMode.VIDEO,num_faces=1)
lm=vision.FaceLandmarker.create_from_options(opt)
LIPS=[61,146,91,181,84,17,314,405,321,375,291,409,270,269,267,0,37,39,40,185]  # dış dudak konturu
cap=cv2.VideoCapture(src); W,H=int(cap.get(3)),int(cap.get(4)); fps=cap.get(5)
p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-c:v','libx264','-preset','fast','-crf','15','-pix_fmt','yuv420p',dst],stdin=subprocess.PIPE)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
cx,cy=W/2,H*0.45; n=0; lipbox=None
while True:
    ok,f=cap.read()
    if not ok: break
    sm=cv2.resize(f,(W//2,H//2))
    r=lm.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(sm,cv2.COLOR_BGR2RGB)),int(n*1000/fps))
    out=f.astype(np.float32)
    if r.face_landmarks:
        L=r.face_landmarks[0]
        fx=np.mean([L[i].x for i in (33,263,1)])*W; fy=np.mean([L[i].y for i in (33,263,1)])*H
        cx=cx*0.85+fx*0.15; cy=cy*0.85+(fy+260)*0.15
        pts=np.array([[L[i].x*W,L[i].y*H] for i in LIPS],np.int32)
        # dudak maskesi: konturdan biraz içeride, yumuşak kenar
        m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[pts],255)
        m=cv2.erode(m,np.ones((5,5),np.uint8)); m=cv2.GaussianBlur(m,(0,0),5).astype(np.float32)/255*0.55
        x0,y0=pts.min(0)-20; x1,y1=pts.max(0)+20
        x0,y0=max(0,x0),max(0,y0); x1,y1=min(W,x1),min(H,y1)
        roi=f[y0:y1,x0:x1]
        smooth=cv2.bilateralFilter(roi,9,28,6).astype(np.float32)
        mm=m[y0:y1,x0:x1,None]
        out[y0:y1,x0:x1]=out[y0:y1,x0:x1]*(1-mm)+smooth*mm
    # kesimsiz derinlik: geniş net elips, kenarlarda sigma 4 yumuşama + %10 kenar karartma
    d=np.sqrt(((xx-cx)/470)**2+((yy-cy)/820)**2)
    a=np.clip((d-0.85)/0.6,0,1)[...,None]*0.85
    bl=cv2.GaussianBlur(out,(0,0),4)
    out=out*(1-a)+bl*a
    vig=1-np.clip((d-0.9)/1.2,0,1)*0.10
    out=out*vig[...,None]
    p.stdin.write(np.clip(out,0,255).astype(np.uint8).tobytes()); n+=1
p.stdin.close(); p.wait(); print('kare',n)
