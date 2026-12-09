import mediapipe as mp, numpy as np, math
from mediapipe.tasks.python import vision, BaseOptions
M='/tmp/claude-0/s/797914534803/scratchpad/ai/models/face_landmarker.task'
def make():
    o=vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=M),output_face_blendshapes=True,output_facial_transformation_matrixes=True,num_faces=1)
    return vision.FaceLandmarker.create_from_options(o)
def gaze(lm,rgb):
    r=lm.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(rgb)))
    if not r.face_blendshapes: return None
    b={c.category_name:c.score for c in r.face_blendshapes[0]}
    m=np.array(r.facial_transformation_matrixes[0])[:3,:3]
    pitch=math.degrees(math.asin(-m[2,1])) if abs(m[2,1])<1 else 0
    yaw=math.degrees(math.atan2(m[2,0],m[2,2]))
    down=(b['eyeLookDownLeft']+b['eyeLookDownRight'])/2
    up=(b['eyeLookUpLeft']+b['eyeLookUpRight'])/2
    hor=(b['eyeLookOutLeft']-b['eyeLookInLeft']+b['eyeLookInRight']-b['eyeLookOutRight'])/2
    blink=(b['eyeBlinkLeft']+b['eyeBlinkRight'])/2
    return dict(pitch=round(pitch,1),yaw=round(yaw,1),down=round(down,2),up=round(up,2),hor=round(hor,2),blink=round(blink,2))
if __name__=='__main__':
    import sys,cv2
    lm=make()
    for f in sys.argv[1:]:
        im=cv2.cvtColor(cv2.imread(f),cv2.COLOR_BGR2RGB); print(f,gaze(lm,cv2.resize(im,(540,960))))
