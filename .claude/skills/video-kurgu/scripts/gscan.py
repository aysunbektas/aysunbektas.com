# kullanım: gscan.py a b [fps]  -> stdout json kare listesi
import sys,subprocess,json,numpy as np
sys.path.insert(0,'/tmp/claude-0/s/797914534803/scratchpad/ai/code')
from gaze import make,gaze
A='/tmp/claude-0/s/797914534803/scratchpad/ai/'
def scan(a,b,fps=5,lm=None):
    lm=lm or make()
    p=subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',str(a),'-t',str(b-a),'-i',A+'raw/IMG_7413.MOV','-vf',f'fps={fps},scale=540:960','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True)
    fr=np.frombuffer(p.stdout,np.uint8).reshape(-1,960,540,3)
    return [dict(t=round(a+k/fps,2),**(gaze(lm,f) or {})) for k,f in enumerate(fr)]
if __name__=='__main__':
    a,b=float(sys.argv[1]),float(sys.argv[2]); print(json.dumps(scan(a,b,float(sys.argv[3]) if len(sys.argv)>3 else 5)))
