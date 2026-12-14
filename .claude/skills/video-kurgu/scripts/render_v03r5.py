import json,subprocess,sys,numpy as np,soundfile as sf
from PIL import Image,ImageDraw
A='/tmp/claude-0/s/797914534803/scratchpad/ai/'
SK='/home/user/aysunbektas.com/.claude/skills/video-kurgu/assets/'
E=json.load(open(A+'events.json'))
OUT=sys.argv[1] if len(sys.argv)>1 else A+'out/v1.mp4'
CRF=sys.argv[2] if len(sys.argv)>2 else '18'
# SFX karışımı
sr=48000; VOL={'title':0.42,'click':0.32,'pop':0.45,'whoosh':0.28,'msg':0.3}
mix=np.zeros(int((E['TOT']+2)*sr))
rng=np.random.default_rng(7)
def bp(x,lo,hi):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/sr); X[(f<lo)|(f>hi)]=0; return np.fft.irfft(X,len(x))
def key(space=False):
    n=int(0.16*sr); t=np.arange(n)/sr; y=np.zeros(n)
    # basış: tok gövde + keskin tık
    body=np.sin(2*np.pi*(150 if space else 210+rng.uniform(-25,25))*t)*np.exp(-t/0.018)*0.55
    click=bp(rng.standard_normal(n),1800,7000)*np.exp(-t/0.0035)
    y+=body+click*0.9
    # bırakış (60–80 ms sonra, daha hafif)
    d=int(rng.uniform(0.06,0.08)*sr); r=bp(rng.standard_normal(n-d),2200,6500)*np.exp(-t[:n-d]/0.0025)*0.35
    y[d:]+=r
    return y/np.abs(y).max()
for k,t in E['SFX']:
    if k in ('title','zoom'): continue  # başlık sesi sonradan, seçilen alternatifle eklenir
    if k in ('key','space'):
        x=key(k=='space')*(0.32*rng.uniform(0.8,1.0))
    else:
        x,r=sf.read(A+'sfx/title_hit.wav' if k=='title' else SK+f'sfx/{k}.wav')
        if x.ndim>1: x=x.mean(1)
        if r!=sr: x=np.interp(np.arange(0,len(x),r/sr),np.arange(len(x)),x)
        x=x/np.abs(x).max()*VOL[k]
    i=int(max(0,t)*sr); mix[i:i+len(x)]+=x[:len(mix)-i]
sf.write(A+'clicks.wav',mix,sr)
# başlık sesi (Aysun seçimi: 2 daktilo zili) – loudnorm SONRASI, demodaki seviyeyle
tm=np.zeros(int((E['TOT']+2)*sr)); tx,_=sf.read(A+'sfx/opt/2_daktilo_zili_lv.wav')
if tx.ndim>1: tx=tx.mean(1)
for k,t in E['SFX']:
    if k=='title': i=int(max(0,t)*sr); tm[i:i+len(tx)]+=tx[:len(tm)-i]
zx,_=sf.read(A+'sfx/opt/5_swish_vurus_lv.wav')
if zx.ndim>1: zx=zx.mean(1)
for k,t in E['SFX']:
    if k=='zoom': i=int(max(0,t)*sr); tm[i:i+len(zx)]+=0.8*zx[:len(tm)-i]
sf.write(A+'titles.wav',tm,sr)
# yuvarlak köşe maskesi (video kartları)
def mask(w,h,r=18):
    if w>=1080: r=0
    p=A+f'cards/mask_{w}x{h}.png'
    m=Image.new('L',(w,h),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),r,fill=255); m.save(p); return p
cmd=['ffmpeg','-nostdin','-v','error','-y','-i',A+'kaba_rt.mov']
fc=[]; ins=1; base='0:v'; k=0
fc.append(f"[{base}]null[b0]")
base='b0'
# soru anlarında yakınlaşma: aynı anın büyütülmüş kopyası tam kare bindirilir (yazı/kartlar üstte kalır)
for j,Z in enumerate(E.get('ZOOM',[])):
    a,b=Z['a'],Z['b']; px,py=Z['px'],Z['py']
    cmd+=['-ss',str(a),'-t',str(round(b-a,3)),'-i',A+'kaba_rt.mov']
    ze='1'
    for t0,z in Z['steps']:
        tt=round(t0-a,3); ze=f"if(gte(t,{tt}),{z}-({z}-({ze}))*pow(1-min(1,(t-{tt})/0.13),3),{ze})"
    fc.append(f"[{ins}:v]setpts=PTS-STARTPTS,scale=w='trunc(1080*({ze})/2)*2':h=-2:eval=frame,setpts=PTS+{a}/TB[zm{j}];[{base}][zm{j}]overlay=x='{px}-{px}*w/1080':y='{py}-{py}*h/1920':enable='between(t,{a},{b})':eof_action=pass[zo{j}]")
    ins+=1; base=f'zo{j}'
# bakış kapatma: bulanık + koyulaştırılmış kopya, 0,15 sn yumuşak geçişle
for j,(a,b) in enumerate(E.get('BLUR',[])):
    cmd+=['-ss',str(a-0.1),'-t',str(round(b-a+0.2,3)),'-i',A+'kaba_rt.mov']
    fc.append(f"[{ins}:v]setpts=PTS-STARTPTS,gblur=sigma=42,eq=brightness=-0.13:saturation=0.75,format=rgba,fade=in:st=0.1:d=0.15:alpha=1,fade=out:st={b-a-0.05}:d=0.15:alpha=1,setpts=PTS+{a-0.1}/TB[bz{j}];[{base}][bz{j}]overlay=enable='between(t,{a-0.1},{b+0.1})':eof_action=pass[bl{j}]")
    ins+=1
    base=f'bl{j}'
def grow(lbl,a,b,w,C):
    return f"fade=out:st={b-a-0.25}:d=0.25:alpha=1,setpts=PTS+{a}/TB,scale=w='{w}*(0.9+0.1*min(1,max(0,(t-{C})/0.12)))':h=-1:eval=frame[{lbl}]"
for g in E['G']:
    k+=1; a,b=g['a'],g['b']; C=a if (g.get('nocur') or g['k']=='G10') else a+0.45
    if g['k']=='G4':
        imgs=g['imgs']; n=len(imgs); seg=(b-C)/n
        for j,im in enumerate(imgs):
            s0=C+j*seg; s1=b if j==n-1 else C+(j+1)*seg+0.12
            cmd+=['-loop','1','-t',str(round(s1-a+0.3,3)),'-i',im]
            if j==0:
                fc.append(f"[{ins}:v]format=rgba,"+grow(f'im{k}_{j}',a,s1,g['w'],C)+f";[{base}][im{k}_{j}]overlay=x='{g['cx']}-w/2':y='{g['cy']}-h/2':enable='between(t,{C},{s1})':eof_action=pass[b{k}_{j}]")
            else:
                fc.append(f"[{ins}:v]format=rgba,scale={g['w']}:-1,fade=in:st=0:d=0.12:alpha=1,"+(f"fade=out:st={s1-s0-0.25}:d=0.25:alpha=1," if j==n-1 else "")+f"setpts=PTS+{s0}/TB[im{k}_{j}];[{base}][im{k}_{j}]overlay=x='{g['cx']}-w/2':y='{g['cy']}-h/2':enable='between(t,{s0},{s1})':eof_action=pass[b{k}_{j}]")
            base=f'b{k}_{j}'; ins+=1
    elif 'vid' in g:
        w=g['w']; h=int(round(w/g['ar']/2)*2)
        cmd+=['-ss',str(g['vss']),'-t',str(round(b-a+0.5,3)),'-i',g['vid'],'-loop','1','-t',str(round(b-a+0.5,3)),'-i',mask(w,h)]
        fc.append(f"[{ins}:v]fps=30,scale={w}:-2,crop={w}:{h},format=rgba[vv{k}];[{ins+1}:v]format=gray,scale={w}:{h}[mm{k}];[vv{k}][mm{k}]alphamerge,"+(f"fade=in:st=0:d=0.12:alpha=1,fade=out:st={b-a-0.12}:d=0.12:alpha=1,setpts=PTS+{a}/TB[im{k}]" if g['k']=='F' else grow(f'im{k}',a,b,w,C))+f";[{base}][im{k}]overlay=x='{g['cx']}-w/2':y='{g['cy']}-h/2':enable='between(t,{C},{b})':eof_action=pass[b{k}]")
        base=f'b{k}'; ins+=2
    else:
        cmd+=['-loop','1','-t',str(round(b-a+0.5,3)),'-i',g['img']]
        if g['k']=='G10':
            fc.append(f"[{ins}:v]format=rgba,fade=out:st={b-a-0.25}:d=0.25:alpha=1,setpts=PTS+{a}/TB,scale=w='{g['w']}*(0.85+0.15*min(1,max(0,(t-{a})/0.14)))':h=-1:eval=frame[im{k}];[{base}][im{k}]overlay=x='{g['cx']}-w/2':y='{g['cy']}-h/2':enable='between(t,{a},{b})':eof_action=pass[b{k}]")
        else:
            fc.append(f"[{ins}:v]format=rgba,"+grow(f'im{k}',a,b,g['w'],C)+f";[{base}][im{k}]overlay=x='{g['cx']}-w/2':y='{g['cy']}-h/2':enable='between(t,{C},{b})':eof_action=pass[b{k}]")
        base=f'b{k}'; ins+=1
    if g['k']=='G10' or g.get('nocur'): continue
    # imleç: sağ alttan kayar, tıklar
    cmd+=['-loop','1','-t','1.4','-i',SK+'cursor.png']
    TX=g['cx']+g['w']*0.22; TY=g['cy']-60
    fc.append(f"[{ins}:v]format=rgba,fade=out:st=1.0:d=0.25:alpha=1,setpts=PTS+{a}/TB,scale=w='iw*if(between(t,{C}-0.03,{C}+0.07),0.86,1)':h=-1:eval=frame[cu{k}];[{base}][cu{k}]overlay=x='{TX}+(1040-{TX})*pow(1-min(1,(t-{a})/0.38),3)-4':y='{TY}+(1880-{TY})*pow(1-min(1,(t-{a})/0.38),3)-4':enable='between(t,{a},{a+1.3})':eof_action=pass[c{k}]")
    base=f'c{k}'; ins+=1
fc.append(f"[{base}]ass={A}final.ass:fontsdir=/usr/share/fonts/opentype/inter,format=yuv420p[v]")
cmd+=['-i',A+'clicks.wav','-i',A+'titles.wav']
FXF=[]
MUTE=''.join(f"volume=0:enable='between(t,{a},{b})'," for a,b in E.get('MUTE',[]))
for kind,s0,s1 in E.get('FX',[]):
    en=f"enable='between(t,{s0},{s1})'"
    if kind=='phone': FXF+=[f"highpass=f=480:{en}",f"lowpass=f=3200:{en}",f"equalizer=f=1700:t=q:w=1.2:g=5:{en}",f"asoftclip=type=tanh:{en}",f"volume=2.0:{en}"]
    if kind=='radio': FXF+=[f"highpass=f=280:{en}",f"lowpass=f=4800:{en}",f"equalizer=f=2400:t=q:w=1:g=4:{en}",f"acrusher=bits=11:mix=0.25:{en}",f"volume=1.5:{en}"]
DRM=[(s0,s1) for kind,s0,s1 in E.get('FX',[]) if kind=='dream']
fxs=(','+','.join(FXF)) if FXF else ''
if DRM:
    gate='+'.join(f"between(t,{s0},{s1+0.9})" for s0,s1 in DRM)
    dry='+'.join(f"between(t,{s0},{s1})" for s0,s1 in DRM)
    fc.append(f"[0:a]"+MUTE+(open(A+"code/chain.txt").read().strip()+",rubberband=pitch=0.971:formant=preserved:pitchq=quality,equalizer=f=190:t=q:w=0.9:g=3,equalizer=f=3200:t=q:w=1.4:g=-1.5,highshelf=f=9000:g=0.5,acompressor=threshold=-22dB:ratio=2.5:attack=12:release=140:makeup=1.5,asoftclip=type=tanh")+fxs+f",asplit[dr][wt];[wt]volume=0:enable='not({gate})',aecho=0.8:0.85:90|170|260:0.45|0.32|0.22,highpass=f=300,lowpass=f=6000,volume=0.9[wet];[dr]volume=0.82:enable='{dry}'[dry];[dry][wet]amix=inputs=2:normalize=0:duration=first[vx]")
    VX='vx'
else:
    fc.append(f"[0:a]"+MUTE+(open(A+"code/chain.txt").read().strip()+",rubberband=pitch=0.971:formant=preserved:pitchq=quality,equalizer=f=190:t=q:w=0.9:g=3,equalizer=f=3200:t=q:w=1.4:g=-1.5,highshelf=f=9000:g=0.5,acompressor=threshold=-22dB:ratio=2.5:attack=12:release=140:makeup=1.5,asoftclip=type=tanh")+fxs+"[vx]"); VX='vx'
fc.append(f"[{VX}]anull[vo];[{ins}:a]aformat=sample_rates=48000:channel_layouts=stereo[ck];[vo][ck]amix=inputs=2:normalize=0:duration=first,apad=pad_dur=4,loudnorm=I=-14:TP=-1.5:LRA=8[ln];[{ins+1}:a]aformat=sample_rates=48000:channel_layouts=stereo[tt];[ln][tt]amix=inputs=2:normalize=0:duration=longest,atrim=0:{E['TOT']+0.05},alimiter=limit=0.78:level=disabled[a]")
cmd+=['-filter_complex',';'.join(fc),'-map','[v]','-map','[a]','-c:v','libx264','-preset','medium','-crf',CRF,'-r','30','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',OUT]
subprocess.run(cmd,check=True); print('ok',OUT)
