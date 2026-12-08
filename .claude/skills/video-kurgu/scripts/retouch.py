# Hafif ten rötuşu: yalnızca cilt bölgesinde kenar koruyan yumuşatma + parlama azaltma
import cv2, numpy as np, subprocess, sys
src, dst = sys.argv[1], sys.argv[2]
S_SMOOTH, S_SHINE = 0.45, 0.6
cap=cv2.VideoCapture(src); W=int(cap.get(3)); H=int(cap.get(4)); fps=cap.get(5)
p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-i',src,'-map','0:v','-map','1:a','-c:v','libx264','-preset','fast','-crf','16','-pix_fmt','yuv420p','-c:a','copy',dst],stdin=subprocess.PIPE)
k=np.ones((5,5),np.uint8); n=0
while True:
    ok,f=cap.read()
    if not ok: break
    ycc=cv2.cvtColor(f,cv2.COLOR_BGR2YCrCb)
    m=cv2.inRange(ycc,(60,135,85),(255,175,130))
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,k,iterations=2)
    m=cv2.GaussianBlur(m,(0,0),6).astype(np.float32)/255
    sm=cv2.bilateralFilter(f,9,40,7).astype(np.float32)
    ff=f.astype(np.float32)
    out=ff*(1-m[...,None]*S_SMOOTH)+sm*(m[...,None]*S_SMOOTH)
    L=out.mean(2); hi=np.clip((L-175)/60,0,1)*m*S_SHINE
    out=out*(1-hi[...,None]*0.1)
    p.stdin.write(np.clip(out,0,255).astype(np.uint8).tobytes()); n+=1
p.stdin.close(); p.wait(); print('kare',n)
