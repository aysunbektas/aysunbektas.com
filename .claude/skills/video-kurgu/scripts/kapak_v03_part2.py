"""Part 2 kapak: büyük '2027 / pazarlama / trendleri / part 2' kişinin önünde, çene altında, sola yaslı; yalnız yazı bandı yumuşak karartılır."""
import numpy as np, mediapipe as mp
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from mediapipe.tasks import python as mpt
from mediapipe.tasks.python import vision as V
A='/tmp/claude-0/s/797914534803/scratchpad/ai/'
BOLD="/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
W,H=1080,1920; WHITE,ORANGE=(255,255,255,255),(255,138,84,255); TRACK=-0.045; M=58
FL=V.FaceLandmarker.create_from_options(V.FaceLandmarkerOptions(base_options=mpt.BaseOptions(model_asset_path=A+'models/face_landmarker.task'),num_faces=1))
def F(s): return ImageFont.truetype(BOLD,int(s))
def tw(t,f,tr=TRACK): return sum(f.getlength(c) for c in t)+tr*f.size*(len(t)-1)
def put(d,x,y,t,f,fill,tr=TRACK):
    for c in t: d.text((x,y),c,font=f,fill=fill,anchor="ls"); x+=f.getlength(c)+tr*f.size
def cover(src,out,bottom=1560,exp=0.92):
    im=Image.open(src).convert('RGB').resize((W,H),Image.LANCZOS)
    im=Image.eval(im,lambda v:int(v*exp))
    L=FL.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.asarray(im))).face_landmarks[0]; chin=L[152].y*H
    fs=196
    while tw('pazarlama',F(fs))>W-2*M: fs-=2
    pf=F(fs*0.42)
    # satır tabanları (alttan yukarı): part 2, trendleri, pazarlama, 2027
    b_part=bottom; b3=b_part-pf.size*1.12; b2=b3-0.90*fs; b1=b2-0.80*fs
    top=b1-0.72*0.62*fs
    assert top>chin+50, (top,chin)
    base=im.convert('RGBA')
    yy=np.arange(H); t0=top-140; gr=np.clip((yy-t0)/260,0,1)*0.55
    g=Image.fromarray((np.tile(gr[:,None],(1,W))*255).astype(np.uint8))
    base=Image.composite(Image.new('RGBA',(W,H),(0,0,0,255)),base,g)
    rows=[('2027',F(fs*0.62),ORANGE,b1),('pazarlama',F(fs),WHITE,b2),('trendleri',F(fs),WHITE,b3),('part 2',pf,ORANGE,b_part)]
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); ds=ImageDraw.Draw(sh); tx=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(tx)
    for t,f,c,y in rows: put(ds,M,y+5,t,f,(0,0,0,190)); put(d,M,y,t,f,c)
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12))); base.alpha_composite(tx)
    base.convert('RGB').save(out,quality=95); print(out,'fs',fs,'çene',int(chin),'yazı',int(top),'-',bottom)
if __name__=='__main__':
    K=A+'kapak/'
    for i in (1,2,5): cover(K+f'p2_aday2_{i}_rt.jpg',K+f'Part2_kapak_aday{i}.jpg')
