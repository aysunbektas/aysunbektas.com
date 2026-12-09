import sys,numpy as np,soundfile as sf
src,times,out,dur=sys.argv[1],sys.argv[2],sys.argv[3],float(sys.argv[4])
x,sr=sf.read(src); x=x.mean(1) if x.ndim>1 else x
env=np.convolve(np.abs(x),np.ones(96)/96,'same'); thr=np.percentile(env,96); hits=[];i=0
while i<len(env):
    if env[i]>thr: pk=i+np.argmax(env[i:i+int(0.01*sr)]); hits.append(pk); i=pk+int(0.08*sr)
    else: i+=1
L=int(0.085*sr); clips=[]
for h in hits:
    a=h-int(0.003*sr)
    if a<0 or a+L>len(x): continue
    c=x[a:a+L].copy(); c*=np.r_[np.ones(L-int(0.035*sr)),np.linspace(1,0,int(0.035*sr))]
    # tek, temiz vuruş: ilk 15 ms'den sonra enerji düşmeli
    e1=np.abs(c[:int(0.015*sr)]).mean(); e2=np.abs(c[int(0.03*sr):]).mean()
    if e2<0.35*e1: clips.append(c/np.abs(c).max())
rng=np.random.default_rng(7); o=np.zeros(int(dur*sr))
for t in [float(v) for v in open(times).read().split()]:
    c=clips[rng.integers(len(clips))]*rng.uniform(0.8,1); i=int(t*sr); o[i:i+len(c)]+=c[:max(0,len(o)-i)]
sf.write(out,o/np.abs(o).max()*0.9,sr); print(src,len(clips),'temiz tık')
