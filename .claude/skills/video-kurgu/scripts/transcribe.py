import sys, json, wave, numpy as np
from faster_whisper import WhisperModel
m = WhisperModel(sys.argv[1], device="cpu", compute_type="int8")
out = {}
for p in sys.argv[2:]:
    segs, info = m.transcribe((lambda w: np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768)(wave.open(p)), language="tr", word_timestamps=True, vad_filter=False, beam_size=5)
    res = []
    for s in segs:
        res.append({"start": s.start, "end": s.end, "text": s.text, "words": [[w.start, w.end, w.word, w.probability] for w in s.words]})
        print(f"{p.split('/')[-1]} [{s.start:6.2f}-{s.end:6.2f}] {s.text}", flush=True)
    out[p] = res
json.dump(out, open(sys.argv[2].rsplit('/',1)[0] + "/transcript.json", "w"), ensure_ascii=False, indent=1)
