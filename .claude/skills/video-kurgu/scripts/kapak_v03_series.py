"""Kapak v2 (Aysun): büyük '2027 pazarlama trendleri' yazısı, küçük bir kısmı başın ARKASINDA kalır (kişi maskesi yazının üstüne);
altta küçük soru. Kılavuz §11: küçük harf, Inter Display Bold sıkı, tek turuncu grup ('2027'), 3:4 ızgara y 240–1680."""
import sys, numpy as np, mediapipe as mp
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
from scipy import ndimage
A='/tmp/claude-0/s/797914534803/scratchpad/ai/'
BOLD="/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
W,H=1080,1920; WHITE,ORANGE=(255,255,255,255),(232,93,42,255); TRACK=-0.045; M=72
opt=mp.tasks.vision.ImageSegmenterOptions(base_options=mp.tasks.BaseOptions(model_asset_path=A+'models/selfie_mc.tflite'),output_confidence_masks=True)
SEG=mp.tasks.vision.ImageSegmenter.create_from_options(opt)
sys.path.insert(0,'/home/user/aysunbektas.com/.claude/skills/video-kurgu/scripts'); from gaze import make; LM=make()
def F(s): return ImageFont.truetype(BOLD,int(s))
def tw(t,f,tr=TRACK): return sum(f.getlength(c) for c in t)+tr*f.size*(len(t)-1)
def put(d,x,y,t,f,fill,tr=TRACK):
    for c in t: d.text((x,y),c,font=f,fill=fill,anchor="ls"); x+=f.getlength(c)+tr*f.size
def person_mask(im):
    bg=np.squeeze(SEG.segment(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.asarray(im))).confidence_masks[0].numpy_view())
    fg=(1-bg)>0.5; lab,n=ndimage.label(fg); s=ndimage.sum(fg,lab,range(1,n+1)); fg=ndimage.binary_fill_holes(lab==(np.argmax(s)+1))
    soft=np.clip((1-bg)*1.0,0,1)*ndimage.binary_dilation(fg,iterations=3)
    return fg, Image.fromarray((soft*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
def chin(im):
    r=LM.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.asarray(im))); return max(q.y for q in r.face_landmarks[0])*H
def cover(src,out,part,q_lines,layout='top',hide=0.30):
    im=Image.open(src).convert('RGB')
    if im.size!=(W,H):
        w,h=im.size; a=min(w,h*9/16); b=a*16/9; im=im.crop(((w-a)/2,(h-b)/2,(w+a)/2,(h+b)/2)).resize((W,H),Image.LANCZOS)
    fg,alpha=person_mask(im); ch=chin(im)
    ys=np.where(fg.any(1))[0]; head_top=ys[0]
    base=ImageEnhance.Brightness(im).enhance(0.9).convert('RGBA')
    L=[('2027',ORANGE),('pazarlama',WHITE),('trendleri',WHITE)]
    if layout=='top':   # başın üstünde, son satırın alt kısmı saçın arkasında
        fs=int((head_top+hide*0.72*0- 255)/(0.72+0.92*2-hide*0.72))
        fs=min(fs,int(F(200).size*(W-2*M)/tw('pazarlama',F(200))))
        b3=head_top+hide*0.72*fs; bl=[b3-0.92*2*fs,b3-0.92*fs,b3]
        xs=[M]*3
    else:               # başın yanında, sağa yaslı; ilk harfler başın kenarının arkasında
        # en büyük yazı boyu: başın kenarı her satırın ilk harfini en fazla ~28 px örtsün (harf okunur kalsın)
        for fs in range(190,100,-2):
            b1=head_top+0.72*fs+40; bl=[b1,b1+0.92*fs,b1+1.84*fs]; xs=[W-M-tw(t,F(fs)) for t,_ in L]
            ov=[]
            for x,y in zip(xs,bl):
                band=fg[int(y-0.72*fs):int(y)]; cols=np.where(band.any(0))[0]
                ov.append((cols.max()-x) if len(cols) else -999)
            if max(ov)<=28: break
        print('örtme px',[int(o) for o in ov])
    f=F(fs)
    # yazı arkası karartma (üst ve alt), yumuşak
    gr=np.zeros(H)
    top_txt=bl[0]-0.72*fs-90; bot_txt=bl[2]+90
    yy=np.arange(H)
    gr=np.maximum(gr,np.clip(1-np.maximum(top_txt-yy,yy-bot_txt)/200,0,1)*0.5)
    qf=F(64); qlead=64*1.02; qy0=max(ch+90,1260); qbot=qy0+qlead*(len(q_lines)-1)
    gr=np.maximum(gr,np.clip(1-np.maximum((qy0-60)-yy,yy-(qbot+40))/220,0,1)*0.55)
    g=Image.fromarray((np.tile(gr[:,None],(1,W))*255).astype(np.uint8))
    base=Image.composite(Image.new('RGBA',(W,H),(0,0,0,255)),base,g)
    person=base.copy(); person.putalpha(alpha)
    # büyük yazı katmanı (gölgeli) -> kişi üstüne biner
    txt=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(txt)
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); ds=ImageDraw.Draw(sh)
    for (t,c),x,y in zip(L,xs,bl): put(ds,x,y+4,t,f,(0,0,0,140)); put(d,x,y,t,f,c)
    # 'part n' küçük etiket: 2027'nin yanında, aynı taban çizgisi
    ft=F(max(40,fs*0.30)); px=(xs[0]+tw('2027',f)+fs*0.12) if layout=='top' else xs[0]-tw(f'part {part}',ft)-fs*0.12
    put(ds,px,bl[0]+3,f'part {part}',ft,(0,0,0,140),0); put(d,px,bl[0],f'part {part}',ft,WHITE,0)
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10))); base.alpha_composite(txt); base.alpha_composite(person)
    # soru: küçük, çenenin altında, kişinin önünde
    d=ImageDraw.Draw(base); sq=Image.new('RGBA',(W,H),(0,0,0,0)); dq=ImageDraw.Draw(sq)
    for i,t in enumerate(q_lines):
        x=M if layout=='top' else W-M-tw(t,qf)
        put(dq,x,qy0+i*qlead+3,t,qf,(0,0,0,150))
    base.alpha_composite(sq.filter(ImageFilter.GaussianBlur(8)))
    for i,t in enumerate(q_lines):
        x=M if layout=='top' else W-M-tw(t,qf); put(d,x,qy0+i*qlead,t,qf,WHITE)
    base.convert('RGB').save(out,quality=95)
    print(out,'baş',head_top,'fs',fs,'yazı',int(bl[0]-0.72*fs),'-',int(bl[2]),'soru',int(qy0),'-',int(qbot))
if __name__=='__main__':
    K=A+'kapak/'
    cover(K+'p1_foto.jpg',K+'Part1_kapak.jpg',1,['yapay zekâ çağında','markalar nasıl ayrışacak?'])
    cover(K+'c01.png',K+'Part2_kapak.jpg',2,['herkes aynı araçları kullanırken','farkı ne yaratacak?'],layout=int(sys.argv[1]) if len(sys.argv)>1 else 150)
