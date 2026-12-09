# Arka planı derinlikli gibi bulanıklaştır: kişi maskesi (rembg) + zamansal yumuşatma + kenar inceltme
# + kişinin rengi arka plana sızmasın diye arka planı önce doldur (inpaint), sonra bulanıklaştır.
import cv2, numpy as np, subprocess, sys
from rembg import remove, new_session
from PIL import Image
src,dst,ss,t,sig=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5])
S=new_session('u2net_human_seg')
p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-ss',str(ss),'-t',str(t),'-i',src,'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
W,H=1080,1920; o=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-ss',str(ss),'-t',str(t),'-i',src,'-map','0:v','-map','1:a','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-shortest',dst],stdin=subprocess.PIPE)
prev=None
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    f=np.frombuffer(b,np.uint8).reshape(H,W,3)
    sm=cv2.resize(f,(540,960))
    m=np.array(remove(Image.fromarray(cv2.cvtColor(sm,cv2.COLOR_BGR2RGB)),session=S,only_mask=True)).astype(np.float32)/255
    m=cv2.resize(m,(W,H),interpolation=cv2.INTER_LINEAR)
    if prev is not None: m=0.6*m+0.4*prev          # titremeyi azalt
    prev=m
    hard=(m>0.5).astype(np.uint8)
    # arka planı doldur: kişiyi biraz genişletip inpaint (küçük çözünürlükte)
    dil=cv2.dilate(hard,np.ones((25,25),np.uint8))
    small=cv2.resize(f,(270,480)); dm=cv2.resize(dil,(270,480),interpolation=cv2.INTER_NEAREST)
    bg=cv2.inpaint(small,dm,5,cv2.INPAINT_TELEA); bg=cv2.resize(bg,(W,H))
    bgf=f.copy(); bgf[dil>0]=bg[dil>0]
    blur=cv2.GaussianBlur(bgf,(0,0),sig)
    # kenar: hafif yumuşak geçiş (saç uçları için)
    a=cv2.GaussianBlur(m,(0,0),2.0); a=np.clip((a-0.15)/0.7,0,1)[...,None]
    out=(f*a+blur*(1-a)).astype(np.uint8)
    o.stdin.write(out.tobytes())
o.stdin.close(); o.wait(); print('bitti')
