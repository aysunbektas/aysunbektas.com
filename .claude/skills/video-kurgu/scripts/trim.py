# kelime sınırlarından ses enerjisine göre ince kesim + iç duraksama delikleri
import wave,numpy as np
A='/tmp/claude-0/s/797914534803/scratchpad/ai/'
w=wave.open(A+'au/full48.wav'); SR=48000
X=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2)[:,0].astype(np.float32)/32768
HOP=480  # 10 ms
n=len(X)//HOP
E=20*np.log10(np.sqrt((X[:n*HOP].reshape(n,HOP)**2).mean(1))+1e-9)
FLOOR=np.percentile(E,15)
def db(t0,t1): return E[int(t0*100):int(t1*100)]
def speech_thr(a,b):
    seg=db(a,b); p90=np.percentile(seg,90)
    return max(FLOOR+10,p90-30)
def fine(a,b,pre=0.10,post=0.15,look=0.35):
    """a,b: whisper kelime sınırları. Gerçek konuşma başı/sonu enerjiden."""
    th=speech_thr(a,b)
    # baş: a-look .. a+0.25 arasında ilk 'konuşma' karesi (3 ardışık)
    s0=int((a-look)*100); s1=int((a+0.25)*100); on=None
    for i in range(s0,s1):
        if (E[i:i+3]>th).all(): on=i/100; break
    if on is None: on=a
    # son: b-0.2 .. b+look arasında son konuşma karesi
    e0=int((b-0.25)*100); e1=int((b+look)*100); off=None
    for i in range(e1,e0,-1):
        if (E[i-3:i]>th).all(): off=i/100; break
    if off is None: off=b
    return round(on-pre,3),round(off+post,3),th
def holes(a,b,th,minp=0.30,keep=0.18):
    """a..b içindeki >=minp sessizlikleri keep'e indir: (s,e) çıkarılacak aralıklar"""
    seg=E[int(a*100):int(b*100)]<th-3
    H=[];i=0
    while i<len(seg):
        if seg[i]:
            j=i
            while j<len(seg) and seg[j]: j+=1
            d=(j-i)/100
            if d>=minp and i>5 and j<len(seg)-5:
                cut=d-keep; s=a+i/100+keep/2; H.append((round(s,3),round(s+cut,3)))
            i=j
        else: i+=1
    return H
