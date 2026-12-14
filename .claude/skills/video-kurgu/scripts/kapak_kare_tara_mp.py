import subprocess,numpy as np,json,cv2,mediapipe as mp
from mediapipe.tasks import python as mpt
from mediapipe.tasks.python import vision as V
FL=V.FaceLandmarker.create_from_options(V.FaceLandmarkerOptions(base_options=mpt.BaseOptions(model_asset_path='models/face_landmarker.task'),output_face_blendshapes=True,num_faces=1))
HL=V.HandLandmarker.create_from_options(V.HandLandmarkerOptions(base_options=mpt.BaseOptions(model_asset_path='models/hand_landmarker.task'),num_hands=2))
T0,T1,FPS=93.9,191.17,10; W,H=540,960
p=subprocess.Popen(['ffmpeg','-v','error','-ss',str(T0),'-t',str(T1-T0),'-i','kaba_rt.mov','-vf',f'fps={FPS},scale={W}:{H}','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE)
rows=[];i=0
K=['jawOpen','mouthFunnel','mouthPucker','mouthStretchLeft','mouthStretchRight','mouthLowerDownLeft','mouthLowerDownRight','mouthUpperUpLeft','mouthUpperUpRight','mouthSmileLeft','mouthSmileRight','mouthLeft','mouthRight','mouthRollLower','mouthRollUpper','mouthPressLeft','mouthPressRight','mouthFrownLeft','mouthFrownRight','eyeBlinkLeft','eyeBlinkRight','eyeLookDownLeft','eyeLookDownRight','browInnerUp']
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    fr=np.frombuffer(b,np.uint8).reshape(H,W,3); t=round(T0+i/FPS,3); i+=1
    im=mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(fr))
    f=FL.detect(im)
    if not f.face_landmarks: continue
    L=f.face_landmarks[0]; bs={c.category_name:round(c.score,3) for c in f.face_blendshapes[0]}
    chin=L[152].y*H; fh=chin-L[10].y*H
    # dudak aralığı (iç dudak 13-14) yüz yüksekliğine oranla, ağız köşe eğimi
    gap=(L[14].y-L[13].y)*H/fh
    tilt=np.degrees(np.arctan2((L[291].y-L[61].y)*H,(L[291].x-L[61].x)*W))
    eyetilt=np.degrees(np.arctan2((L[263].y-L[33].y)*H,(L[263].x-L[33].x)*W))
    h=HL.detect(im); rise=None
    for hl in h.hand_landmarks:
        tip=min(hl[k].y for k in (4,8,12,16,20))*H; r=(chin+1.6*fh-tip)/fh
        rise=r if rise is None else max(rise,r)
    sh=cv2.Laplacian(cv2.cvtColor(fr,cv2.COLOR_RGB2GRAY),cv2.CV_64F).var()
    rows.append(dict(t=t,gap=round(gap,4),mtilt=round(float(tilt-eyetilt),1),hand=rise,sh=round(sh),**{k:bs[k] for k in K}))
json.dump(rows,open('au/cover_scan2.json','w')); print(len(rows))
