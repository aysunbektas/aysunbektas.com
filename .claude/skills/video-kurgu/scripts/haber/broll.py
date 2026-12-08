# efektli başlık + Coca-Cola resmi görselleri için RGBA klip üretimi (PIL kareleri → qtrle mov)
import subprocess, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FD='/usr/share/fonts/opentype/inter/'; FPS=30
def write(frames_iter, n, w, h, out):
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{w}x{h}','-r',str(FPS),'-i','-','-c:v','qtrle','-pix_fmt','argb',out],stdin=subprocess.PIPE)
    for f in frames_iter: p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait(); return out
def ease(x): x=min(max(x,0),1); return 1-(1-x)**3
def back(x):
    x=min(max(x,0),1); c=1.9; return 1+(c+1)*(x-1)**3+c*(x-1)**2

def title(out, dur, lines=('DÜNYADAN MARKA','HABERLERİ'), width=980, top=110, color=(255,255,255)):
    """harf harf aşağıdan zıplayarak gelir, sonra yumuşak bir dalga ile salınır, sonda yukarı süzülüp kaybolur"""
    W,H=1080,620
    lay=[]; y=top
    for li,txt in enumerate(lines):
        s=200
        while True:
            f=ImageFont.truetype(FD+'InterDisplay-Black.otf',s); w=f.getlength(txt)
            if w<=width: break
            s-=2
        asc,desc=f.getmetrics(); cap=f.getbbox('H')[3]-f.getbbox('H')[1]
        x=(W-w)/2; chars=[]
        for i,ch in enumerate(txt):
            chars.append((ch,x+f.getlength(txt[:i+1])-f.getlength(ch),f))
        lay.append((chars,y,f,cap)); y+=cap+int(s*0.28)
    N=int(dur*FPS); allc=[(c,ly,li) for li,(chars,ly,f,cap) in enumerate(lay) for c in chars]
    def frames():
        for k in range(N):
            t=k/FPS; im=Image.new('RGBA',(W,H),(0,0,0,0)); sh=Image.new('RGBA',(W,H),(0,0,0,0))
            d=ImageDraw.Draw(im); ds=ImageDraw.Draw(sh)
            fade_out=1-ease((t-(dur-0.28))/0.28)
            for j,((ch,x,f),ly,li) in enumerate(allc):
                t0=0.035*j; u=(t-t0)/0.42
                if u<=0: continue
                a=min(1,u*2.5)*fade_out
                yoff=(1-back(u))*70 + 9*math.sin(2*math.pi*0.9*(t-0.5)-j*0.55)*ease((t-0.6)/0.5) - 40*(1-fade_out)
                if a<=0: continue
                cap_off=f.getbbox(ch)[1] if ch.strip() else 0
                pos=(x,ly+yoff-f.getbbox('H')[1])
                d.text(pos,ch,font=f,fill=color+(int(255*a),))
                ds.text((pos[0]+3,pos[1]+6),ch,font=f,fill=(30,8,6,int(170*a)))
            sh=sh.filter(ImageFilter.GaussianBlur(7)); sh.alpha_composite(im)
            yield sh
    return write(frames(),N,W,H,out), (W,H)

def fullscreen_still(src, out, dur, credit=None, zoom=0.07):
    """G7: tam ekran – arkada bulanık dolgu, önde genişliğe oturan görsel, yavaş itme"""
    W,H=1080,1920; im=Image.open(src).convert('RGB')
    bg=im.resize((int(im.width*H/im.height),H)); l=(bg.width-W)//2; bg=bg.crop((l,0,l+W,H)).filter(ImageFilter.GaussianBlur(40))
    bg=Image.blend(bg,Image.new('RGB',(W,H),(0,0,0)),0.35)
    N=int(dur*FPS)
    fc=ImageFont.truetype(FD+'InterDisplay-SemiBold.otf',30)
    def frames():
        for k in range(N):
            t=k/FPS; z=1+zoom*t/dur; fw=int(W*1.32*z); fh=int(im.height*fw/im.width)
            fg=im.resize((fw,fh),Image.LANCZOS); fr=bg.copy().convert('RGBA')
            # ön görsel bölgesi: dikeyde ortalı, kenarları yumuşak
            x=(W-fw)//2; y=(H-fh)//2-60
            fr.paste(fg,(x,y))
            if credit:
                d=ImageDraw.Draw(fr); d.text((W//2,y+fh+18),credit,font=fc,fill=(255,255,255,200),anchor='mt')
            a=int(255*min(1,t/0.18,(dur-t)/0.18)); fr.putalpha(a)
            yield fr
    return write(frames(),N,W,H,out)

def card(src, out, dur, width=900, credit=None, radius=34):
    """G3: önde, göğüs-masa hizasında yuvarlak köşeli kart; hafif zıplayarak gelir"""
    im=Image.open(src).convert('RGB'); w=width; h=int(im.height*w/im.width)
    pad=40; W,H=w+2*pad,h+2*pad
    base=Image.new('RGBA',(W,H),(0,0,0,0)); m=Image.new('L',(w,h),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),radius,fill=255)
    shadow=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(shadow).rounded_rectangle((pad,pad+12,pad+w,pad+h+12),radius,fill=(0,0,0,140)); shadow=shadow.filter(ImageFilter.GaussianBlur(16))
    base.alpha_composite(shadow); ph=im.resize((w,h),Image.LANCZOS).convert('RGBA'); ph.putalpha(m); base.alpha_composite(ph,(pad,pad))
    ImageDraw.Draw(base).rounded_rectangle((pad,pad,pad+w-1,pad+h-1),radius,outline=(255,255,255,235),width=5)
    if credit:
        fc=ImageFont.truetype(FD+'InterDisplay-SemiBold.otf',28); d=ImageDraw.Draw(base)
        d.text((pad+w-22,pad+h-18),credit,font=fc,fill=(255,255,255,235),anchor='rb',stroke_width=2,stroke_fill=(0,0,0,170))
    N=int(dur*FPS)
    def frames():
        for k in range(N):
            t=k/FPS; s=0.86+0.14*back(t/0.32); a=min(1,t/0.15,(dur-t)/0.2)
            fr=Image.new('RGBA',(W,H),(0,0,0,0)); sc=base.resize((max(1,int(W*s)),max(1,int(H*s))),Image.LANCZOS)
            fr.alpha_composite(sc,((W-sc.width)//2,(H-sc.height)//2+int((1-ease(t/0.3))*40)))
            al=np.asarray(fr).copy(); al[...,3]=(al[...,3]*max(a,0)).astype(np.uint8)
            yield Image.fromarray(al)
    return write(frames(),N,W,H,out),(W,H)
