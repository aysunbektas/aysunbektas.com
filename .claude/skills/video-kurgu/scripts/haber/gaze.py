import cv2, json, sys, numpy as np, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
opt=vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path='/home/user/work/face_landmarker.task'),running_mode=vision.RunningMode.VIDEO,output_face_blendshapes=True,output_facial_transformation_matrixes=True,num_faces=1)
lm=vision.FaceLandmarker.create_from_options(opt)
cap=cv2.VideoCapture(sys.argv[1]); out=open(sys.argv[2],'w'); step=int(sys.argv[3]) if len(sys.argv)>3 else 6
i=0
K=['eyeLookDownLeft','eyeLookDownRight','eyeLookUpLeft','eyeLookUpRight','eyeLookInLeft','eyeLookInRight','eyeLookOutLeft','eyeLookOutRight','eyeBlinkLeft','eyeBlinkRight','mouthSmileLeft','mouthSmileRight','jawOpen']
while True:
    ok=cap.grab()
    if not ok: break
    if i%step==0:
        ok,f=cap.retrieve()
        f=cv2.resize(f[0:1100],(540,550))
        r=lm.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(f,cv2.COLOR_BGR2RGB)),int(i*1000/30))
        d={'t':round(i/30,3)}
        if r.face_blendshapes:
            b={c.category_name:c.score for c in r.face_blendshapes[0]}
            for k in K: d[k]=round(b[k],3)
            M=np.array(r.facial_transformation_matrixes[0]); R=M[:3,:3]
            d['pitch']=round(float(np.degrees(np.arcsin(-R[1,2]))),1); d['yaw']=round(float(np.degrees(np.arcsin(R[0,2]))),1)
        out.write(json.dumps(d)+"\n")
    i+=1
print('bitti')
