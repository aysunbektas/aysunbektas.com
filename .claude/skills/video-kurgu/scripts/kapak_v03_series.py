"""Video 03 seri kapakları: kılavuz §11 (küçük harf, Inter Display Bold sıkı, tek turuncu grup, yazı yüze binmez,
3:4 ızgara güvenli alan y 240–1680, ×0.9 pozlama, sadece yazı arkası yumuşak karartma). Logo yerine seri etiketi."""
import sys, numpy as np, mediapipe as mp
sys.path.insert(0,'/home/user/aysunbektas.com/.claude/skills/video-kurgu/scripts')
from gaze import make
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
BOLD="/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
TAGS=44
W,H=1080,1920; WHITE,ORANGE=(255,255,255,255),(232,93,42,255); TRACK=-0.045; M=72
lm=make()
def F(s): return ImageFont.truetype(BOLD,s)
def tw(t,f): return sum(f.getlength(c) for c in t)+TRACK*f.size*(len(t)-1)
def put(d,x,y,t,f,fill,track=TRACK):
    for c in t: d.text((x,y),c,font=f,fill=fill,anchor="ls"); x+=f.getlength(c)+track*f.size
def face_box(im):
    r=lm.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.array(im.convert('RGB'))))
    p=np.array([[q.x*W,q.y*H] for q in r.face_landmarks[0]]); return p[:,1].min(),p[:,1].max(),p[:,0].min(),p[:,0].max()
def cover(src,out,tag,small,big,align='l',fb0=150):
    im=Image.open(src).convert('RGB'); 
    if im.size!=(W,H):  # 9:16'ya kırp + ölçekle
        w,h=im.size; tw_=min(w,h*9/16); th=tw_*16/9; im=im.crop(((w-tw_)/2,(h-th)/2,(w+tw_)/2,(h+th)/2)).resize((W,H),Image.LANCZOS)
    top_face,chin,_,_=face_box(im)
    im=ImageEnhance.Brightness(im).enhance(0.9).convert('RGBA')
    fb=F(fb0)
    while max(tw(b,fb) for b in big)>W-2*M-10: fb=F(fb.size-2)
    fo=F(int(fb.size*0.62)); ft=F(TAGS); lead=fb.size*0.92
    while tw(small,fo)>W-2*M-10: fo=F(fo.size-2)
    block=TAGS+34+fo.size*0.9+len(big)*lead
    top=max(chin+45,1040); at_top=top+block>1680
    if at_top: top=260
    if at_top and top+block>top_face-30:   # sığmıyorsa yazıyı küçült
        while top+block>top_face-30 and fb.size>90:
            fb=F(fb.size-4); fo=F(min(fo.size,int(fb.size*0.62))); lead=fb.size*0.92; block=TAGS+34+fo.size*0.9+len(big)*lead
    ty=top+TAGS; y0=ty+34+fo.size*0.9
    g=Image.new('L',(1,H)); a0=top-140; a1=int(top+block+120)
    for y in range(H):
        if at_top: a=1 if y<a1-200 else max(0,1-(y-(a1-200))/200)
        else: a=0 if y<a0-200 else min(1,(y-(a0-200))/200)
        g.putpixel((0,y),int(255*0.58*a**1.2))
    im=Image.composite(Image.new('RGBA',(W,H),(0,0,0,255)),im,g.resize((W,H)))
    lines=[(ty,tag,ft,(255,255,255,235),0.0),(y0,small,fo,ORANGE,TRACK)]+[(y0+lead*(i+1)-(fb.size*0.0),b,fb,WHITE,TRACK) for i,b in enumerate(big)]
    lines[2:]=[(y0+fo.size*0.2+lead*(i+1),b,fb,WHITE,TRACK) for i,b in enumerate(big)]
    def X(t,f,tr): 
        if align=='l': return M
        return (W-(sum(f.getlength(c) for c in t)+tr*f.size*(len(t)-1)))/2
    sh=Image.new('RGBA',im.size,(0,0,0,0)); ds=ImageDraw.Draw(sh)
    for y,t,f,c,tr in lines: put(ds,X(t,f,tr),y+3,t,f,(0,0,0,130),tr)
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12))); d=ImageDraw.Draw(im)
    for y,t,f,c,tr in lines: put(d,X(t,f,tr),y,t,f,c,tr)
    im.convert('RGB').save(out,quality=95); print(out,'chin',int(chin),'top',int(top),'üstte' if at_top else 'altta','fb',fb.size,'bitiş',int(top+block))
