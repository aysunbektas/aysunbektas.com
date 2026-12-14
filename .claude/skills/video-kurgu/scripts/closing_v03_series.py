# Kapanış grafiği: "kalabalıkta tek farklı"
# Donan yüz -> koyu zemin + birbirinin aynısı gri noktalar (aynı ritimde nabız; "hızlandıracak"tan sonra hızlanır)
# -> "farklı" anında tek nokta turuncu olur, büyür, ekranı kaplar -> sayfalar turuncu zeminde
# Kullanım: python3 closing.py cfg.json out.mp4
import json, sys, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
W,H,FPS=1080,1920,30
OR=(232,93,42); DARK=(20,18,17); GREY=(120,116,112); WHITE=(255,255,255)
FB='/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf'
cfg=json.load(open(sys.argv[1])); out=sys.argv[2]
D=cfg['dur']; TD=cfg['t_diff']; TFAST=cfg.get('t_fast',1e9)
pages=cfg['pages']   # [{t0,t1,y,lines:[{size, words:[[t,w,col]]}]}]
freeze=Image.open(cfg['freeze']).convert('RGB').resize((W,H))
_F={}
def font(s):
    if s not in _F: _F[s]=ImageFont.truetype(FB,s)
    return _F[s]
def ease(x): x=min(max(x,0),1); return 1-(1-x)**3
COLS,ROWS=7,12; R=34; gx=W/COLS; gy=H/ROWS
dots=[((i+0.5)*gx,(j+0.5)*gy) for j in range(ROWS) for i in range(COLS)]
WIN=(3,7); wx,wy=(WIN[0]+0.5)*gx,(WIN[1]+0.5)*gy
FILL=math.hypot(max(wx,W-wx),max(wy,H-wy))+30
COL={'w':WHITE,'o':OR,'d':DARK,'h':WHITE}
def page_height(pg): return sum(int(L['size']*1.06) for L in pg['lines'])
def draw_page(im,pg,t,dark):
    ov=Image.new('RGBA',(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
    fade_out=1-ease((t-pg['t1'])/0.18)
    y=pg['y']
    if dark:
        hh=page_height(pg); od.rounded_rectangle((60,y-40,W-60,y+hh+30),radius=28,fill=DARK+(225,))
    for L in pg['lines']:
        s0=L['size']; ws=L['words']
        tot=od.textlength(' '.join(w[1] for w in ws),font=font(s0))
        if tot>720: s0=int(s0*720/tot)   # GÜVENLİ ALAN: x 114–880
        widths=[od.textlength(w[1],font=font(s0)) for w in ws]; sp=od.textlength(' ',font=font(s0))
        x=497-(sum(widths)+sp*(len(ws)-1))/2
        for w,wd in zip(ws,widths):
            if t>=w[0]:
                k=ease((t-w[0])/0.16); s=max(8,int(s0*(1.10-0.10*k)))
                dx=(wd-od.textlength(w[1],font=font(s)))/2
                od.text((x+dx,y+(s0-s)*0.5+(1-k)*20),w[1],font=font(s),fill=COL[w[2]]+(int(255*k),))
            x+=wd+sp
        y+=int(s0*1.06)
    if fade_out<1:
        a=np.array(ov); a[...,3]=(a[...,3]*fade_out).astype(np.uint8); ov=Image.fromarray(a)
    im.paste(ov,(0,0),ov)
def frame(t):
    if t<0.45:
        z=1+0.06*ease(t/0.45); fw,fh=int(W*z),int(H*z)
        im=freeze.resize((fw,fh)).crop(((fw-W)//2,(fh-H)//2,(fw-W)//2+W,(fh-H)//2+H))
        im=Image.blend(im,Image.new('RGB',(W,H),DARK),ease(t/0.45))
    else: im=Image.new('RGB',(W,H),DARK)
    d=ImageDraw.Draw(im,'RGBA')
    # nabız: hızlandıracak'tan sonra frekans artar (faz sürekli)
    f1,f2=1.4,3.6
    ph=2*math.pi*(f1*t if t<TFAST else f1*TFAST+f2*(t-TFAST))
    pulse=0.5+0.5*math.sin(ph); appear=ease((t-0.3)/0.6)
    for k,(x,y) in enumerate(dots):
        st=ease((t-0.3-0.012*k)/0.35)
        if st<=0: continue
        r=R*(0.88+0.12*pulse)*st
        d.ellipse((x-r,y-r,x+r,y+r),fill=GREY+(int((140+70*pulse)*appear),))
    if t>=TD-0.12:
        r0=R*1.3*(1+0.3*math.sin(min(1,(t-TD+0.12)/0.25)*math.pi))
        grow=ease((t-(TD+0.12))/0.5); r=r0+(FILL-r0)*grow
        d.ellipse((wx-r,wy-r,wx+r,wy+r),fill=OR+(255,))
    for pg in pages:
        if pg['t0']<=t<pg['t1']+0.18:
            draw_page(im,pg,t,dark=pg['t0']<TD)
    if t>=TD+0.9:
        d=ImageDraw.Draw(im,'RGBA'); a=int(255*ease((t-TD-0.9)/0.4)); f=font(30)
        s='PAZARLAMA KULİSİ  ·  2027 PAZARLAMA TRENDLERİ'
        d.text((497-d.textlength(s,font=f)/2,300),s,font=f,fill=DARK+(a,))
    return im
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
                    '-c:v','libx264','-preset','medium','-crf','14','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
for n in range(int(round(D*FPS))): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close(); p.wait(); print('ok',out)
