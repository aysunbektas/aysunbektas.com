import json, wave, numpy as np
from faster_whisper import WhisperModel
I=json.load(open('/home/user/work/coca/islands.json'))
U=[]
for s,e,_ in I:
    if U and s-U[-1][1]<0.8: U[-1][1]=e
    else: U.append([s,e])
w=wave.open('/home/user/work/coca/a16.wav');a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
m=WhisperModel('mobiuslabsgmbh/faster-whisper-large-v3-turbo',device='cpu',compute_type='int8',cpu_threads=4)
out=open('/home/user/work/coca/utt.jsonl','w')
for s,e in U:
    s0=max(0,s-0.25);e0=e+0.3
    segs,_=m.transcribe(a[int(s0*16000):int(e0*16000)],language='tr',word_timestamps=True,beam_size=5,vad_filter=False,condition_on_previous_text=False,initial_prompt="Coca-Cola, Dünyadan Marka Haberleri, Nashville, Enjoy Joy, Times Meydanı, Noel Baba.")
    ws=[[round(x.start+s0,2),round(x.end+s0,2),x.word.strip(),round(x.probability,2)] for g in segs for x in g.words]
    out.write(json.dumps({"s":s,"e":e,"text":' '.join(x[2] for x in ws),"words":ws},ensure_ascii=False)+"\n");out.flush()
print('bitti')
