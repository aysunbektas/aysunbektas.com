import soundfile as sf,numpy as np,sys
B=[(60,100),(100,160),(160,250),(250,400),(400,700),(700,1200),(1200,2500),(2500,4500),(4500,8000),(8000,14000)]
def spec(f):
    x,sr=sf.read(f)
    if x.ndim>1: x=x.mean(1)
    n=4096; fr=[]
    for i in range(0,len(x)-n,n):
        s=x[i:i+n]
        if np.sqrt((s**2).mean())<0.01: continue
        fr.append(np.abs(np.fft.rfft(s*np.hanning(n)))**2)
    P=np.mean(fr,0); f=np.fft.rfftfreq(n,1/sr); tot=P[(f>60)&(f<14000)].sum()
    return [10*np.log10(P[(f>=a)&(f<b)].sum()/tot) for a,b in B]
r=spec(sys.argv[1]); t=spec(sys.argv[2])
print(' '.join(f"{a}:{y-x:+.1f}" for (a,b),x,y in zip(B,r,t)))
