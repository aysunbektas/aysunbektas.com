"""Kapak v3 (Aysun): büyük '2027 / pazarlama / trendleri' (alt kenarı başın arkasında), 'part n' başlığın sağ altında,
soru sağa yaslı, yüze/boyna binmeyen boş alanda (kişi maskesine göre satır satır sığdırılır). Kişinin üstü karartılmaz."""
import sys, numpy as np, mediapipe as mp
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
from scipy import ndimage
A='/tmp/claude-0/s/797914534803/scratchpad/ai/'
BOLD="/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
W,H=1080,1920; WHITE,ORANGE=(255,255,255,255),(255,138,84,255); TRACK=-0.045; M=56; GAP=36   # 2027 için bir tık açık turuncu
opt=mp.tasks.vision.ImageSegmenterOptions(base_options=mp.tasks.BaseOptions(model_asset_path=A+'models/selfie_mc.tflite'),output_confidence_masks=True)
SEG=mp.tasks.vision.ImageSegmenter.create_from_options(opt)
def F(s): return ImageFont.truetype(BOLD,int(s))
def tw(t,f,tr=TRACK): return sum(f.getlength(c) for c in t)+tr*f.size*(len(t)-1)
def put(d,x,y,t,f,fill,tr=TRACK):
    for c in t: d.text((x,y),c,font=f,fill=fill,anchor="ls"); x+=f.getlength(c)+tr*f.size
def person_mask(im):
    bg=np.squeeze(SEG.segment(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.asarray(im))).confidence_masks[0].numpy_view())
    fg=(1-bg)>0.5; lab,n=ndimage.label(fg); s=ndimage.sum(fg,lab,range(1,n+1)); fg=ndimage.binary_fill_holes(lab==(np.argmax(s)+1))
    soft=np.clip(1-bg,0,1)*ndimage.binary_dilation(fg,iterations=3)
    return fg, Image.fromarray((soft*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
def right_edge(fg,y0,y1): 
    band=fg[max(0,int(y0)):int(y1)]; c=np.where(band.any(0))[0]; return c.max() if len(c) else 0
def cover(src,out,part,question,layout,hide=0.18,qfs=66,qmode='col',top_min=242,swap=False,shade=0.38,tcol=None,fs_fix=None,g1=0.86,g2=0.92):
    im=Image.open(src).convert('RGB')
    if im.size!=(W,H):
        w,h=im.size; a=min(w,h*9/16); b=a*16/9; im=im.crop(((w-a)/2,(h-b)/2,(w+a)/2,(h+b)/2)).resize((W,H),Image.LANCZOS)
    fg,alpha=person_mask(im); head_top=np.where(fg.any(1))[0][0]
    base=im.convert('RGBA')
    S=[0.66,1.0,1.0]  # 2027 küçük, turuncu; asıl büyüklük 'pazarlama trendleri'de
    TC=tcol or ORANGE
    L=[('2027',WHITE),('pazarlama',TC),('trendleri',TC)] if swap else [('2027',ORANGE),('pazarlama',WHITE),('trendleri',WHITE)]
    def geom(fs,b3):
        b2=b3-g2*fs; b1=b2-g1*fs; return [b1,b2,b3]
    if layout=='top':
        best=None
        for fs in range(260,100,-2):
            if tw('pazarlama',F(fs))>W-2*M: continue
            b3=head_top+hide*0.72*fs; bl=geom(fs,b3)
            if bl[0]-0.72*S[0]*fs>=top_min: best=fs; break
        fs=fs_fix or best; bl=geom(fs,head_top+hide*0.72*fs); xs=[M]*3
    else:
        for fs in range(240,100,-2):
            b1=max(260+0.72*0.72*fs,head_top+0.5*0.72*fs); bl=[b1,b1+0.86*fs,b1+1.78*fs]
            xs=[W-M-tw(t,F(fs*k)) for (t,_),k in zip(L,S)]
            ov=[right_edge(fg,y-0.72*fs*k,y)-x for x,y,k in zip(xs,bl,S)]
            if max(ov)<=28: break
    # başlığın arkasına hafif karartma (yalnızca yazı bandı, kişi üstüne değil)
    yy=np.arange(H); t0=bl[0]-0.72*S[0]*fs-80; t1=bl[2]+60
    gr=np.clip(1-np.maximum(t0-yy,yy-t1)/180,0,1)*shade
    g=Image.fromarray((np.tile(gr[:,None],(1,W))*255).astype(np.uint8))
    base=Image.composite(Image.new('RGBA',(W,H),(0,0,0,255)),base,g)
    person=im.convert('RGBA'); person.putalpha(alpha)   # kişi orijinal parlaklıkta, karartmasız
    txt=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(txt); sh=Image.new('RGBA',(W,H),(0,0,0,0)); ds=ImageDraw.Draw(sh)
    for (t,c),x,y,k in zip(L,xs,bl,S): f=F(fs*k); put(ds,x,y+4,t,f,(0,0,0,150 if c==WHITE else 200)); put(d,x,y,t,f,c)
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10))); base.alpha_composite(txt); base.alpha_composite(person)
    # part n: başlığın sağ altında, kişinin önünde
    pf=F(max(58,fs*0.36)); ptxt=f'part {part}'
    if layout=='top': px=xs[2]+tw('trendleri',F(fs))+fs*0.14; py=bl[2]
    else: px=W-M-tw(ptxt,pf,0); py=bl[2]+pf.size*1.15
    for qfs in range(qfs,40,-2):   # soru sütunu: atlama olmadan sığana kadar küçült
        qf=F(qfs); words=question.split(); lines=[]; y=(bl[2] if layout=='top' else py)+pf.size*1.3+qfs*0.6; okk=True
        while words:
            avail=W-M-(right_edge(fg,y-qfs*0.8,y+qfs*0.25)+GAP)
            if avail<tw(words[0],qf): okk=False; break
            ln=words.pop(0)
            while words and tw(ln+' '+words[0],qf)<=avail: ln+=' '+words.pop(0)
            lines.append((ln,y)); y+=qfs*1.04
        if okk: break
    if qmode=='bottom':
        qf=F(qfs); words=question.replace('|','').split(); half=None
        best=question.split('|')[0].count(' ')+1 if '|' in question else min(range(1,len(words)),key=lambda k:max(tw(' '.join(words[:k]),qf),tw(' '.join(words[k:]),qf)))
        words=question.replace('|','').split()
        L2=[' '.join(words[:best]),' '.join(words[best:])]
        while max(tw(l,qf) for l in L2)>W-2*M: qf=F(qf.size-2)
        lines=[(L2[0],1590-qf.size*1.04),(L2[1],1590)]
    lay=Image.new('RGBA',(W,H),(0,0,0,0)); dl=ImageDraw.Draw(lay); sl=Image.new('RGBA',(W,H),(0,0,0,0)); dsl=ImageDraw.Draw(sl)
    put(dsl,px,py+3,ptxt,pf,(0,0,0,170),0); put(dl,px,py,ptxt,pf,ORANGE if False else WHITE,0)
    for i,(ln,yv) in enumerate(lines):
        x=W-M-tw(ln,qf); put(dsl,x,yv+3,ln,qf,(0,0,0,190)); put(dl,x,yv,ln,qf,WHITE)
    base.alpha_composite(sl.filter(ImageFilter.GaussianBlur(9))); base.alpha_composite(sl.filter(ImageFilter.GaussianBlur(9))); base.alpha_composite(sl.filter(ImageFilter.GaussianBlur(3))); base.alpha_composite(lay)
    base.convert('RGB').save(out,quality=95)
    print(out,'fs',fs,'başlık',int(bl[0]-0.72*S[0]*fs),'-',int(bl[2]),'part',int(py),'soru',[(l,int(v)) for l,v in lines])
if __name__=='__main__':
    K=A+'kapak/'
    cover(K+'p1_foto.jpg',K+'Part1_kapak.jpg',1,'yapay zekâ çağında markalar nasıl ayrışacak?','top',qfs=72,qmode='bottom',fs_fix=188,hide=0.38,g1=0.76,g2=0.90)  # Aysun: bir tık büyük, trendleri başın biraz daha arkasında, 2027 hafif aşağıda
    cover(K+'c02.png',K+'Part2_kapak.jpg',2,'herkes aynı araçları kullanırken| farkı ne yaratacak?','side',qfs=70,qmode='bottom',swap=True,shade=0.55,tcol=(240,100,45,255))
