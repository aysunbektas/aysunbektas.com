import sys, json, wave, numpy as np
from faster_whisper import WhisperModel
M='/root/.cache/huggingface/hub/models--mobiuslabsgmbh--faster-whisper-large-v3-turbo/snapshots/0a363e9161cbc7ed1431c9597a8ceaf0c4f78fcf'
m=WhisperModel(M,device='cpu',compute_type='int8',cpu_threads=4)
for p in sys.argv[1:]:
    w=wave.open(p); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    segs,_=m.transcribe(a,language='tr',word_timestamps=True,beam_size=5,vad_filter=False,condition_on_previous_text=False)
    res=[{"start":s.start,"end":s.end,"text":s.text,"words":[[x.start,x.end,x.word,x.probability] for x in s.words]} for s in segs]
    json.dump(res,open(p.replace('.wav','.json'),'w'),ensure_ascii=False,indent=0)
    print('ok',p,len(res),flush=True)
