import sys,json,numpy as np, soundfile as sf
from faster_whisper import WhisperModel
A='/tmp/claude-0/s/797914534803/scratchpad/ai/'
x,sr=sf.read(A+'au/full.wav',dtype='float32')
m=WhisperModel('large-v3-turbo',device='cpu',compute_type='int8',cpu_threads=8)
spans=json.load(open(sys.argv[1])); res={}
for k,(a,b) in spans.items():
    y=x[int(a*sr):int(b*sr)]; h=int(0.02*sr); n=len(y)//h
    e=20*np.log10(np.sqrt((y[:n*h].reshape(n,h)**2).mean(1))+1e-9)
    thr=np.percentile(e,95)-30
    on=e>thr; segs=[];i=0
    while i<n:
        if on[i]:
            j=i
            while j<n and (on[j] or (j+6<n and on[j:j+6].any())): j+=1
            segs.append((i,j)); i=j
        else: i+=1
    out=[]
    for i,j in segs:
        s,t=a+i*0.02,a+j*0.02
        if t-s<0.12: continue
        z=x[int((s-0.08)*sr):int((t+0.08)*sr)]
        seg,_=m.transcribe(z,language='tr',beam_size=5,vad_filter=False,condition_on_previous_text=False,temperature=0)
        txt=' '.join(q.text.strip() for q in seg)
        out.append([round(s,2),round(t,2),txt])
    res[k]=out
    print(k,' | '.join(f"{s:.2f}-{t:.2f} {w}" for s,t,w in out),flush=True)
json.dump(res,open(sys.argv[2],'w'),ensure_ascii=False)
