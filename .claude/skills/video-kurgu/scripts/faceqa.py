# Yalnız-yazı maskesi yüz kutusuyla (alın-80 .. çene, sol..sağ) çakışıyor mu?
import subprocess,numpy as np,sys,json
A='/tmp/claude-0/s/797914534803/scratchpad/ai/'
ass=sys.argv[1]; t0=float(sys.argv[2]); t1=float(sys.argv[3])
P=json.load(open(A+'plan.json')); T=json.load(open(A+'timeline.json')); FP=json.load(open(A+'facepos.json'))
def face(t):
    pid=None
    for i,p in enumerate(P):
        if T['starts'][i]<=t: pid=p['id']
    return FP.get(pid)
W,H=540,960
cmd=['ffmpeg','-v','error','-f','lavfi','-i',f'color=black:s=1080x1920:r=5:d={t1}','-vf',f'ass={ass}:fontsdir=/usr/share/fonts/opentype/inter,trim=start={t0},setpts=PTS-STARTPTS,scale={W}:{H}','-f','rawvideo','-pix_fmt','gray','-']
p=subprocess.Popen(cmd,stdout=subprocess.PIPE); i=0
while True:
    b=p.stdout.read(W*H)
    if len(b)<W*H: break
    t=t0+i/5; i+=1; f=face(t)
    if not f: continue
    m=np.frombuffer(b,np.uint8).reshape(H,W)>110
    chin,mouth,l,r,fh=f; y0=int((fh-90)/2); y1=int(chin/2); x0=int(l/2); x1=int(r/2)
    n=m[max(y0,0):y1,max(x0,0):x1].sum()
    if n>20: 
        ys,xs=np.nonzero(m[max(y0,0):y1,max(x0,0):x1]); print(round(t,1),int(n),'y',int((ys.min()+y0)*2),int((ys.max()+y0)*2),'yüz',fh-90,chin,l,r)
