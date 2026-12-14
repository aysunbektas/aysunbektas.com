import sys,subprocess,numpy as np
def ld(f,ss=0,t=None,af=None):
    c=['ffmpeg','-v','error','-ss',str(ss)]+(['-t',str(t)] if t else [])+['-i',f]+(['-af',af] if af else [])+['-ac','1','-ar','48000','-f','f32le','-']
    return np.frombuffer(subprocess.run(c,capture_output=True).stdout,np.float32)
f,ss,t=sys.argv[1],float(sys.argv[2]),float(sys.argv[3])
x=ld(f,ss,t); lo=ld(f,ss,t,'lowpass=f=120,lowpass=f=120'); hi=ld(f,ss,t,'highpass=f=4000')
print('peak %.2f dBFS, |x|>0.98 örnek: %d'%(20*np.log10(abs(x).max()),(abs(x)>0.98).sum()))
w=480;n=len(x)//w
R=lambda y:20*np.log10(np.sqrt((y[:n*w].reshape(n,w)**2).mean(1))+1e-9)
rx,rl,rh=R(x),R(lo),R(hi)
for i in np.where((rl-rx>-3)&(rx>-30))[0]: print('LF-patlama %.2f s  tüm %.1f  <120Hz %.1f'%(ss+i*0.01,rx[i],rl[i]))
d=np.diff(rh); 
for i in np.where(d>18)[0]: print('HF-tık %.2f s  +%.1f dB'%(ss+i*0.01,d[i]))
