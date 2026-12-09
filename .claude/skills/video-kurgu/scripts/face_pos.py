import json,subprocess,numpy as np,mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
A='/tmp/claude-0/s/797914534803/scratchpad/ai/'
o=vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=A+'models/face_landmarker.task'),num_faces=1)
lm=vision.FaceLandmarker.create_from_options(o)
P=json.load(open(A+'plan.json'));T=json.load(open(A+'timeline.json'))
out={}
for i,p in enumerate(P):
    s,d=T['starts'][i],T['durs'][i]; R=[]
    for f in (0.2,0.5,0.8):
        t=s+d*f
        b=subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',f'{t:.2f}','-i',A+'kaba.mov','-frames:v','1','-vf','scale=540:960','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
        im=np.frombuffer(b,np.uint8).reshape(960,540,3)
        r=lm.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(im)))
        if r.face_landmarks:
            L=r.face_landmarks[0]; R.append((L[152].y*1920,L[14].y*1920,min(q.x for q in L)*1080,max(q.x for q in L)*1080,L[10].y*1920))
    if R: out[p['id']]=[round(max(x[k] for x in R)) if k<2 else round((min if k in (2,4) else max)(x[k] for x in R)) for k in range(5)]
    print(p['id'],out.get(p['id']),flush=True)
json.dump(out,open(A+'facepos.json','w'))
