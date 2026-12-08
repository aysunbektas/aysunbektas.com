import sys, wave, numpy as np
src, times_file, out, dur = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
w=wave.open(src); sr=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float)/32768
env=np.convolve(np.abs(x),np.ones(96)/96,'same')
thr=np.percentile(env,97)
hits=[]; i=0; gap=int(0.11*sr)
while i<len(env):
    if env[i]>thr:
        pk=i+np.argmax(env[i:i+int(0.01*sr)]); hits.append(pk); i=pk+gap
    else: i+=1
L=int(0.09*sr); pre=int(0.004*sr)
clips=[]
for h in hits:
    a=h-pre
    if a<0 or a+L>len(x): continue
    c=x[a:a+L].copy(); c*=np.r_[np.linspace(0,1,pre),np.ones(L-pre-int(0.03*sr)),np.linspace(1,0,int(0.03*sr))]
    # only isolated, clean hits
    if env[h+int(0.05*sr):h+L].mean() < 0.35*env[h]: clips.append(c/np.abs(c).max())
rng=np.random.default_rng(3); outbuf=np.zeros(int(dur*sr))
times=[float(t) for t in open(times_file).read().split()]
for t in times:
    c=clips[rng.integers(len(clips))]*rng.uniform(0.75,1.0); i=int(t*sr)
    outbuf[i:i+len(c)]+=c[:max(0,len(outbuf)-i)]
outbuf=outbuf/np.abs(outbuf).max()*0.9
o=wave.open(out,'wb'); o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes((outbuf*32767).astype(np.int16).tobytes()); o.close()
print(len(hits),'hits',len(clips),'clean clips',len(times),'keys')
