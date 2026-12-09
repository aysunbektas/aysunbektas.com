import sys,json,subprocess,numpy as np
sys.path.insert(0,'/home/user/aysunbektas.com/.claude/skills/video-kurgu/scripts')
from gaze import make,gaze
A='/tmp/claude-0/s/797914534803/scratchpad/ai/'
lm=make(); spans=json.load(open(sys.argv[1])); out={}
FPS=10
for k,(a,b) in spans.items():
    p=subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',str(a),'-t',str(b-a),'-i',A+'raw/IMG_7413.MOV','-vf',f'fps={FPS},scale=540:960','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    fr=np.frombuffer(p,np.uint8).reshape(-1,960,540,3)
    R=[]
    for i,f in enumerate(fr):
        g=gaze(lm,f); R.append([round(a+i/FPS,2)]+([g['down'],g['hor'],g['yaw'],g['pitch'],g['blink'],g['up']] if g else [None]*6))
    out[k]=R
    flag=''.join('U' if r[6] is not None and r[6]>0.45 and r[5]<0.5 else ('X' if r[1] and r[1]>0.72 and r[5]<0.5 else ('x' if r[1] and r[1]>0.6 else '.')) for r in R)
    print(f"{k:10s} {a:8.2f} {flag}",flush=True)
json.dump(out,open(sys.argv[2],'w'))
