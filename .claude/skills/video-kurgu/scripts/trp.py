import sys,json
from faster_whisper import WhisperModel
import soundfile as sf
A='/tmp/claude-0/s/797914534803/scratchpad/ai/'
m=WhisperModel('large-v3-turbo',device='cpu',compute_type='int8',cpu_threads=8)
x,sr=sf.read(A+'au/full.wav',dtype='float32')
spans=json.load(open(sys.argv[1])); out={}
for k,(a,b) in spans.items():
    seg,_=m.transcribe(x[int(a*sr):int(b*sr)],language='tr',word_timestamps=True,beam_size=5,vad_filter=False,condition_on_previous_text=False,temperature=0)
    W=[[round(a+w.start,2),round(a+w.end,2),w.word.strip()] for s in seg for w in s.words]
    out[k]=W
    print(k,f"{a:.2f}-{b:.2f}",' '.join(f"{w[2]}({w[0]:.2f})" for w in W),flush=True)
json.dump(out,open(sys.argv[2],'w'),ensure_ascii=False)
