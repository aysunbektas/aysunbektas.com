# video_ham + ses_ham -> altyazı (masada), kartlar (tık imleci), seri başlığı, SFX, ses zinciri
import json, subprocess, sys, re, numpy as np, soundfile as sf
from PIL import ImageFont
W='/home/user/work/coca'; OUT=W+'/out'; SK='/home/user/aysunbektas.com/.claude/skills/video-kurgu/assets'
C=json.load(open(sys.argv[1])); TAG=sys.argv[2]; PREV=len(sys.argv)>3 and sys.argv[3]=='prev'
TL=json.load(open(OUT+'/timeline.json')); L={p['label']:p for p in TL}
UW=[w for l in open(W+'/utt.jsonl') for w in json.loads(l)['words']]
TOT=TL[-1]['T1']+C.get('tail',0.0)
def ts(t): t=max(t,0); return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
# ---------- altyazı
FD='/usr/share/fonts/opentype/inter/'
SUBY=C.get('suby',1530); FS=C.get('subfs',56)
fnt=ImageFont.truetype(FD+'InterDisplay-SemiBold.otf',FS)
def chunks(text,maxw=900):
    ws=text.split(); out=[]; cur=[]
    for w in ws:
        t=' '.join(cur+[w])
        if cur and (fnt.getlength(t)>maxw or (cur[-1][-1] in ',.?' and len(' '.join(cur))>14)): out.append(cur); cur=[w]
        else: cur.append(w)
    if cur: out.append(cur)
    return out
ORANGE='&H002A5DE8&'
def emph(w): return bool(re.search(r"\d",w))
ev=[]
SUBS=[]
for p in C['pieces']:
    if not p.get('text') or p.get('nosub'): continue
    t=L[p['label']]; ww=[w for w in UW if p['a']-0.05<=w[0]<p['b']]
    words=p['text'].split(); n=len(words)
    # kelime zamanları: whisper sırasıyla, sayı farkında oransal
    if ww:
        st=[t['T0']+max(0,ww[min(len(ww)-1,int(i*len(ww)/n))][0]-p['a']) for i in range(n)]
    else:
        st=[t['T0']+i*(t['T1']-t['T0'])/n for i in range(n)]
    k=0
    for ch in chunks(p['text']):
        a=st[k]; k+=len(ch); b=st[k]-0.02 if k<n else t['T1']-0.05
        SUBS.append([a,b,ch])
# boşlukları kapat: bir sonraki altyazıya kadar en fazla 0.4 sn tut
SUBS.sort()
for i in range(len(SUBS)-1):
    nx=SUBS[i+1][0]
    if nx-SUBS[i][1]<0.4: SUBS[i][1]=nx-0.01
    SUBS[i][1]=min(SUBS[i][1],nx-0.01)
for a,b,ch in SUBS:
    txt=' '.join(f"{{\\1c{ORANGE}}}{w}{{\\1c&HFFFFFF&}}" if emph(w) else w for w in ch)
    ev.append(f"Dialogue: 0,{ts(a)},{ts(b)},Sub,,0,0,0,,{{\\an2\\pos(540,{SUBY})\\fad(60,60)}}{txt}")
# seri başlığı
for e in C.get('titles',[]):
    t=L[e['label']]; a=t['T0']+e.get('off',0); b=t['T1']+e.get('ext',0)
    ev.append(f"Dialogue: 1,{ts(a)},{ts(b)},Title,,0,0,0,,{{\\an8\\pos(540,{e.get('y',250)})\\fad(220,200)}}{e['text']}")
ass=f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Inter Display SemiBold,{FS},&H00FFFFFF,&H00FFFFFF,&H64000000,&H8C000000,0,0,0,0,100,100,-0.6,0,1,2.2,0,2,60,60,60,1
Style: Title,Inter Display ExtraBold,66,&H002A5DE8,&H00FFFFFF,&H50000000,&H8C000000,0,0,0,0,100,100,-1.5,0,1,0,3,8,60,60,60,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""+"\n".join(ev)+"\n"
open(OUT+'/alt.ass','w').write(ass)
# ---------- görsel katmanları
def rnd(r): return f"format=yuva444p,geq=lum='lum(X,Y)':cb='cb(X,Y)':cr='cr(X,Y)':a='if(gt(abs(W/2-X),W/2-{r})*gt(abs(H/2-Y),H/2-{r}),if(lte(hypot({r}-(W/2-abs(W/2-X)),{r}-(H/2-abs(H/2-Y))),{r}),255,0),255)'"
cmd=['ffmpeg','-nostdin','-v','error','-y','-i',OUT+'/video_ham.mp4','-i',OUT+'/sfx.wav' if False else OUT+'/ses_ham.wav']
fc=[];base='0:v';ins=2;k=0;SFX=[]
for g in C.get('cards',[]):
    t=L[g['label']]; a=t['T0']+g.get('off',0); b=(L[g['to']]['T1'] if 'to' in g else t['T1'])+g.get('ext',0)
    if g.get('full'):
        # G7: tam ekran kart, sen kaybolursun (zemin kartın rengi)
        cmd+=['-loop','1','-t',f'{b-a+0.3:.2f}','-i',g['img']]
        fc.append(f"[{ins}:v]scale=1080:-2,pad=1080:1920:0:(1920-ih)/2-120:color=0x41263D,format=yuva420p,fade=in:st=0:d=0.22:alpha=1,fade=out:st={b-a-0.22:.2f}:d=0.22:alpha=1,setpts=PTS+{a:.3f}/TB[fu{k}];[{base}][fu{k}]overlay=enable='between(t,{a:.3f},{b:.3f})':eof_action=pass[b{k}]")
        base=f'b{k}';ins+=1;k+=1;SFX.append(['whoosh',a-0.12]);continue
    Cc=a+0.45; w=g.get('w',500); cx=g.get('cx',540); cy=g.get('cy',1010)
    cmd+=['-loop','1','-t',f'{b-a+0.3:.2f}','-i',g['img']]
    fc.append(f"[{ins}:v]scale={w}:-2,{rnd(18)},format=rgba,fade=out:st={b-a-0.25:.2f}:d=0.25:alpha=1,setpts=PTS+{a:.3f}/TB,scale=w='{w}*(0.9+0.1*min(1,max(0,(t-{Cc:.3f})/0.12)))':h=-1:eval=frame[im{k}];[{base}][im{k}]overlay=x='{cx}-w/2':y='{cy}-h/2':enable='between(t,{Cc:.3f},{b:.3f})':eof_action=pass[b{k}]")
    base=f'b{k}';ins+=1
    cmd+=['-loop','1','-t','1.4','-i',SK+'/cursor.png']
    TX=cx+w*0.22;TY=cy-60
    fc.append(f"[{ins}:v]format=rgba,fade=out:st=1.0:d=0.25:alpha=1,setpts=PTS+{a:.3f}/TB,scale=w='iw*if(between(t,{Cc-0.03:.3f},{Cc+0.07:.3f}),0.86,1)':h=-1:eval=frame[cu{k}];[{base}][cu{k}]overlay=x='{TX}+(1040-{TX})*pow(1-min(1,(t-{a:.3f})/0.38),3)-4':y='{TY}+(1880-{TY})*pow(1-min(1,(t-{a:.3f})/0.38),3)-4':enable='between(t,{a:.3f},{a+1.3:.3f})':eof_action=pass[c{k}]")
    base=f'c{k}';ins+=1;k+=1;SFX.append(['click',Cc-0.02])
for e in C.get('titles',[]):
    SFX.append(['whoosh',L[e['label']]['T0']+e.get('off',0)-0.15])
for s in C.get('sfx',[]): SFX.append([s[0],L[s[1]]['T0']+s[2]])
fc.append(f"[{base}]subtitles={OUT}/alt.ass:fontsdir={FD},format=yuv420p[v]")
# ---------- SFX izi
sr=48000; VOL={'click':0.55,'pop':0.45,'whoosh':0.22}
sx=np.zeros(int((TOT+2)*sr))
for nm,t in SFX:
    x,r=sf.read(f'{SK}/sfx/{nm}.wav')
    if x.ndim>1: x=x.mean(1)
    if r!=sr: x=np.interp(np.arange(0,len(x),r/sr),np.arange(len(x)),x)
    x=x/np.abs(x).max()*VOL[nm]; i=int(max(0,t)*sr); sx[i:i+len(x)]+=x[:len(sx)-i]
sf.write(OUT+'/sfx.wav',sx,sr)
cmd+=['-i',OUT+'/sfx.wav']
CH="highpass=f=80,afftdn=nr=6:nf=-55,equalizer=f=115:t=q:w=1.2:g=6,equalizer=f=400:t=q:w=1.2:g=-4,equalizer=f=3000:t=q:w=1.5:g=2.5,acrossover=split=160:order=4th[lo][hi];[lo]acompressor=threshold=-32dB:ratio=12:attack=0.3:release=40:knee=2[loc];[loc][hi]amix=inputs=2:normalize=0,acompressor=threshold=-24dB:ratio=4:attack=5:release=100:makeup=2.5,deesser=i=0.5,asoftclip=type=tanh:threshold=0.9"
fc.append(f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo,{CH}[vo];[{ins}:a]aformat=sample_rates=48000:channel_layouts=stereo[fx];[vo][fx]amix=inputs=2:normalize=0:duration=first,afade=t=out:st={TOT-0.35:.2f}:d=0.35,loudnorm=I=-14:TP=-1.5:LRA=8[a]")
q=['-crf','24','-preset','veryfast'] if PREV else ['-crf','18','-preset','medium']
cmd+=['-filter_complex',';'.join(fc),'-map','[v]','-map','[a]','-t',f'{TOT:.3f}','-c:v','libx264',*q,'-r','30','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',f'{OUT}/{TAG}.mp4']
open(OUT+'/cmd.txt','w').write(' '.join(cmd))
subprocess.run(cmd,check=True)
json.dump({'subs':SUBS,'sfx':SFX},open(OUT+f'/{TAG}_events.json','w'),ensure_ascii=False)
print('ok',TAG,round(TOT,2))
