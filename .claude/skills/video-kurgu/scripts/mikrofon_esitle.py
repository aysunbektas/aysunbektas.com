import numpy as np, subprocess, json, soundfile as sf, scipy.signal as s, sys
SP='/tmp/claude-0/-home-user-aysunbektas-com/7359fac8-e048-5336-a58c-069672dfdf3f/scratchpad'
P=json.load(open(SP+'/spot/pieces.json')); sr=48000
MAXB, MAXC = float(sys.argv[1]), float(sys.argv[2])
def rd(path,a=None,b=None,src_mkv=True):
    cmd=['ffmpeg','-v','error']+(['-ss',str(a),'-t',str(b-a)] if a is not None else [])+['-i',path,'-vn','-f','f32le','-ac','1','-ar','48000','-']
    return np.frombuffer(subprocess.run(cmd,capture_output=True).stdout,np.float32)
def ltas(x):
    fr=np.array([np.abs(np.fft.rfft(x[i:i+4096]*np.hanning(4096)))**2 for i in range(0,len(x)-4096,2048)])
    en=fr.sum(1); return fr[en>np.percentile(en,60)].mean(0)
f=np.fft.rfftfreq(4096,1/sr)
ref=ltas(np.concatenate([rd(f'{SP}/spot/px/IMG_7184.mkv',a,b) for (n,a,b,*_) in P if n=='IMG_7184']))
# 7187: mono + gürültü azaltma (tüm dosya)
subprocess.run(['ffmpeg','-v','error','-y','-i',f'{SP}/spot/px/IMG_7187.mkv','-vn','-ac','1','-ar','48000','-af','highpass=f=70,afftdn=nr=14:nf=-52:tn=1','-c:a','pcm_f32le','m7187_dn.wav'],check=True)
x,_=sf.read('m7187_dn.wav')
cur=ltas(np.concatenate([x[int(a*sr):int(b*sr)] for (n,a,b,*_) in P if n=='IMG_7187']))
d=10*np.log10(ref+1e-12)-10*np.log10(cur+1e-12)
# 1/3 oktav yumuşatma
sm=np.zeros_like(d)
for i,fi in enumerate(f):
    if fi<40: continue
    m=(f>=fi/2**(1/6))&(f<=fi*2**(1/6)); sm[i]=d[m].mean()
sm-=np.mean(sm[(f>=500)&(f<=1000)])   # 500-1k referans 0 dB
sm=np.clip(sm,-MAXC,MAXB); sm[f>11000]=np.minimum(sm[f>11000],0); sm[f<150]=np.minimum(sm[f<150],4); sm[f<60]=0
for fq in [100,200,300,500,1000,2000,3000,4000,6000,8000,10000]: print(fq, round(float(sm[np.argmin(abs(f-fq))]),1))
# doğrusal fazlı FIR
taps=s.firwin2(4097, f/(sr/2), 10**(sm/20))
y=s.fftconvolve(x,taps,mode='same')
sf.write(f'm7187_eq_{int(MAXB)}.wav', np.stack([y,y],1), sr, subtype='FLOAT')
print('ok')
