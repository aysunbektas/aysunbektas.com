import sys,json
from faster_whisper import WhisperModel
m=WhisperModel('large-v3-turbo',device='cpu',compute_type='int8',cpu_threads=4)
import soundfile as sf
x,_=sf.read(sys.argv[1],dtype='float32')
seg,_=m.transcribe(x,language='tr',word_timestamps=True,beam_size=3,vad_filter=False,condition_on_previous_text=False)
W=[]
for s in seg:
    for w in s.words: W.append([round(w.start,2),round(w.end,2),w.word.strip(),round(w.probability,2)])
json.dump(W,open(sys.argv[2],'w'),ensure_ascii=False)
print(' '.join(f"{w[2]}" for w in W))
