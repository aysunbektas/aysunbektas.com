import soundfile as sf, numpy as np, json, sys
def ltas(path, excl=()):
    a,sr=sf.read(path); a=a if a.ndim==1 else a.mean(1)
    n=4096; h=2048; win=np.hanning(n); P=[]; E=[]
    for i in range(0,len(a)-n,h):
        t=i/sr
        if any(s<=t<=e for s,e in excl): continue
        x=a[i:i+n]; e=np.sqrt((x**2).mean()); E.append(e); P.append(np.abs(np.fft.rfft(x*win))**2)
    E=np.array(E); P=np.array(P); thr=np.percentile(E,40); sel=E>max(thr,1e-4)
    f=np.fft.rfftfreq(n,1/sr); S=P[sel].mean(0)
    db=10*np.log10(S+1e-20); return f,db,E,sel
bands=[60,80,100,125,160,200,250,315,400,500,630,800,1000,1250,1600,2000,2500,3150,4000,5000,6300,8000,10000,12500]
def bandify(f,db):
    out=[]
    for b in bands:
        m=(f>b/2**(1/6))&(f<b*2**(1/6)); out.append(10*np.log10(np.mean(10**(db[m]/10))))
    out=np.array(out); return out-out[bands.index(1000)]
if __name__=='__main__':
    for p in sys.argv[1:]:
        f,db,E,sel=ltas(p); b=bandify(f,db)
        el=20*np.log10(E[sel]+1e-9); print(p.split('/')[-1], 'dyn p90-p10', round(np.percentile(el,90)-np.percentile(el,10),1))
        print(' '.join(f'{x}:{y:+.0f}' for x,y in zip(bands,b)))
