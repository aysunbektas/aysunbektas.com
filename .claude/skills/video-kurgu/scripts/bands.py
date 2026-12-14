import sys,subprocess,numpy as np
def load(f,af=None):
    c=['ffmpeg','-v','error','-ss','15','-t','60','-i',f]+(['-af',af] if af else [])+['-ac','1','-ar','48000','-f','f32le','-']
    return np.frombuffer(subprocess.run(c,capture_output=True).stdout,np.float32)
B=[(80,200),(200,500),(500,1000),(1000,2500),(2500,5000),(5000,9000),(9000,16000)]
def rep(n,x):
    S=np.abs(np.fft.rfft(x[:len(x)//4800*4800].reshape(-1,4800)*np.hanning(4800),axis=1))**2
    S=S.mean(0); f=np.fft.rfftfreq(4800,1/48000); tot=S[(f>80)&(f<16000)].sum()
    print(n.ljust(8),' '.join(f"{a}-{b}:{10*np.log10(S[(f>=a)&(f<b)].sum()/tot):6.1f}" for a,b in B))
src='out/Video03_Part2_v13_pre.mp4'
rep('ham',load(src)); rep('tok1',load(src,open('code/tok.txt').read().strip())); rep('tok2',load(src,open('code/tok2.txt').read().strip()))
