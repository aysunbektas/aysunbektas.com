# Güvenli alan QA: final video ile ham (kaba_rt) aynı zamandaki kare farkı → bindirme maskesi; güvenli dikdörtgen dışına taşanları raporla
import subprocess,numpy as np,sys,json
# Kullanım: python3 safeqa.py FINAL.mp4 HAM.mov [ham_ofset_sn] [json_sinirlar]
fin,base,off=sys.argv[1],sys.argv[2],float(sys.argv[3]) if len(sys.argv)>3 else 0.0
W,H=270,480; S=4  # 1/4 çözünürlük
def frames(p,ss=0):
    pr=subprocess.Popen(['ffmpeg','-v','error','-ss',str(ss),'-i',p,'-vf',f'fps=4,scale={W}:{H}','-f','rawvideo','-pix_fmt','gray','-'],stdout=subprocess.PIPE)
    while True:
        b=pr.stdout.read(W*H)
        if len(b)<W*H: break
        yield np.frombuffer(b,np.uint8).astype(np.int16).reshape(H,W)
SAFE=json.loads(sys.argv[4]) if len(sys.argv)>4 else dict(top=270,bot=1520,left=114,right=964,right_low=880,low_y=850)  # KURGU_KILAVUZU §6 GÜVENLİ ALAN
bad=[]
for i,(f,g) in enumerate(zip(frames(fin),frames(base,off))):
    d=np.abs(f-g)>40
    if d.mean()>0.45: continue  # tam ekran kart / geçiş
    ys,xs=np.nonzero(d); 
    if len(ys)==0: continue
    X=xs*S; Y=ys*S
    out=(Y<SAFE['top'])|(Y>SAFE['bot'])|(X<SAFE['left'])|((Y<SAFE['low_y'])&(X>SAFE['right']))|((Y>=SAFE['low_y'])&(X>SAFE['right_low']))
    n=out.sum()
    if n>25: bad.append((round(i/4,2),int(n),int(Y[out].min()),int(Y[out].max()),int(X[out].min()),int(X[out].max())))
for b in bad: print(*b)
