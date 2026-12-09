import sys,json,subprocess,numpy as np
sys.path.insert(0,'/home/user/aysunbektas.com/.claude/skills/video-kurgu/scripts')
from gaze import make,gaze
A='/tmp/claude-0/s/797914534803/scratchpad/ai/'
lm=make()
p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-i',A+'kaba.mov','-vf','fps=10,scale=540:960','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
R=[];i=0
while True:
    b=p.stdout.read(540*960*3)
    if len(b)<540*960*3: break
    g=gaze(lm,np.frombuffer(b,np.uint8).reshape(960,540,3))
    R.append([round(i/10,1)]+([g['down'],g['hor'],g['yaw'],g['pitch'],g['blink']] if g else [None]*5)); i+=1
json.dump(R,open(A+'au/g_kaba.json','w'))
sys.path.insert(0,A+'code'); from gq import bad
s=''.join(bad(r) for r in R)
import re
for m in re.finditer(r'[Dd]{4,}|D{3,}',s): print('DOWN',m.start()/10,m.end()/10,m.group())
for m in re.finditer(r'S{6,}',s): print('SIDE',m.start()/10,m.end()/10)
