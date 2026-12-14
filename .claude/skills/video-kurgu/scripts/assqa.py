# Yalnız ASS yazılarını siyah zemine bas, güvenli alan dışına taşan pikselleri raporla
import subprocess,numpy as np,sys
A='/tmp/claude-0/s/797914534803/scratchpad/ai/'
ass=sys.argv[1]; t0=float(sys.argv[2]); t1=float(sys.argv[3])
W,H=540,960
cmd=['ffmpeg','-v','error','-f','lavfi','-i',f'color=black:s=1080x1920:r=5:d={t1}','-vf',f'ass={ass}:fontsdir=/usr/share/fonts/opentype/inter,trim=start={t0},setpts=PTS-STARTPTS,scale={W}:{H}','-f','rawvideo','-pix_fmt','gray','-']
p=subprocess.Popen(cmd,stdout=subprocess.PIPE); i=0; bad=[]
while True:
    b=p.stdout.read(W*H)
    if len(b)<W*H: break
    f=np.frombuffer(b,np.uint8).reshape(H,W)>110; t=t0+i/5; i+=1
    ys,xs=np.nonzero(f)
    if not len(ys): continue
    X=xs*2;Y=ys*2
    o=(Y<270)|(Y>1520)|(X<114)|((Y<850)&(X>964))|((Y>=850)&(X>880))
    if o.sum()>6: bad.append((round(t,1),int(o.sum()),int(Y[o].min()),int(Y[o].max()),int(X[o].min()),int(X[o].max())))
for r in bad: print(*r)
print('N',len(bad))
