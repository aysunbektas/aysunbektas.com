# gözlükteki mavi ekran yansımasını temizle: göz çevresindeki cam bölgesinde mavi/beyaz parlamayı maskele, inpaint + nötrle
import sys, cv2, numpy as np, subprocess, mediapipe as mp
from mediapipe.tasks import python as mpt
from mediapipe.tasks.python import vision
L_EYE=[33,133,159,145,160,144,158,153]; R_EYE=[362,263,386,374,385,380,387,373]
opt=vision.FaceLandmarkerOptions(base_options=mpt.BaseOptions(model_asset_path='/home/user/work/face_landmarker.task'),running_mode=vision.RunningMode.VIDEO,num_faces=1)
det=vision.FaceLandmarker.create_from_options(opt)
def fix(fr,lm):
    H,W=fr.shape[:2]; out=fr.copy(); dbg=np.zeros((H,W),np.uint8)
    P=lambda i:(lm[i].x*W,lm[i].y*H)
    xl,xr=P(127)[0],P(356)[0]; fw=xr-xl; yb=min(P(105)[1],P(334)[1],P(70)[1],P(300)[1]); yn=P(195)[1]
    for (x0,x1) in ((xl,xl+fw*0.5),(xl+fw*0.5,xr)):
        x0,x1=int(x0),int(x1); y0,y1=int(yb-fw*0.12),int(yn+fw*0.05)
        x0,y0=max(x0,0),max(y0,0); x1,y1=min(x1,W),min(y1,H)
        roi=out[y0:y1,x0:x1].astype(np.int32); B,G,R=roi[...,0],roi[...,1],roi[...,2]
        hsv=cv2.cvtColor(roi.astype(np.uint8),cv2.COLOR_BGR2HSV)
        hh,ss,vv=hsv[...,0],hsv[...,1],hsv[...,2]
        blue=((hh>=88)&(hh<=128)&(ss>55)&(vv>95))|((B-R>45)&(B>140))
        glare=(vv>238)&(ss<45)
        # sadece mavi çekirdeğe komşu beyaz parlamayı al
        nb=cv2.dilate(blue.astype(np.uint8),np.ones((9,9),np.uint8))>0
        glare=glare&nb
        m=(blue|glare).astype(np.uint8)*255
        if m.sum()==0: continue
        m=cv2.dilate(m,np.ones((7,7),np.uint8),1)
        inp=cv2.inpaint(roi.astype(np.uint8),m,6,cv2.INPAINT_TELEA).astype(np.float32)
        # ayrıca mavi fazlasını çıkararak nötrle (iris detayını korur)
        neu=roi.astype(np.float32).copy(); ex=np.clip(B-np.maximum(R,G),0,None).astype(np.float32)
        neu[...,0]-=ex*1.1; neu[...,1]-=ex*0.35; neu[...,2]-=ex*0.25; neu=np.clip(neu,0,255)
        mix=0.8*inp+0.2*neu
        a=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),2.0)[...,None]
        out[y0:y1,x0:x1]=(roi*(1-a)+mix*a).clip(0,255).astype(np.uint8); dbg[y0:y1,x0:x1]=m
    return out,dbg
if __name__=='__main__':
    src,dst=sys.argv[1],sys.argv[2]
    cap=cv2.VideoCapture(src); fps=cap.get(5); W=int(cap.get(3)); H=int(cap.get(4))
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-c:v','libx264','-crf','15','-preset','fast','-pix_fmt','yuv420p',dst],stdin=subprocess.PIPE)
    i=0; last=None
    while True:
        ok,fr=cap.read()
        if not ok: break
        sm=cv2.resize(fr,(W//2,H//2)); r=det.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(sm,cv2.COLOR_BGR2RGB)),int(i*1000/fps))
        if r.face_landmarks: last=r.face_landmarks[0]
        if last is not None: fr,_=fix(fr,last)
        p.stdin.write(fr.tobytes()); i+=1
    p.stdin.close(); p.wait(); print('ok',i)
