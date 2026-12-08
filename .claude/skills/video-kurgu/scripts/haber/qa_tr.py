import sys
from faster_whisper import WhisperModel
import soundfile as sf, numpy as np
a,sr=sf.read(sys.argv[1])
if a.ndim>1: a=a.mean(1)
a=np.interp(np.arange(0,len(a),sr/16000),np.arange(len(a)),a).astype(np.float32)
m=WhisperModel('mobiuslabsgmbh/faster-whisper-large-v3-turbo',device='cpu',compute_type='int8',cpu_threads=4)
segs,_=m.transcribe(a,language='tr',word_timestamps=True,beam_size=5,condition_on_previous_text=False)
for s in segs:
    print(f"{s.start:6.2f} "+' '.join(f"{w.word.strip()}[{w.probability:.2f}@{w.start:.1f}]" if w.probability<0.6 else w.word.strip() for w in s.words))
