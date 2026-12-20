# v2: kelime kelime biriken kalın altyazı (masada), büyük rakamlar (G8 + baş üstü), masada dönen dünya, şeritli seri başlığı, tok ses
import json, subprocess, sys, re, difflib, numpy as np, soundfile as sf
from PIL import ImageFont, Image, ImageDraw, ImageFilter
W='/home/user/work/coca'; OUT=W+'/'+json.load(open(sys.argv[1])).get('out','out'); SK='/home/user/aysunbektas.com/.claude/skills/video-kurgu/assets'
C=json.load(open(sys.argv[1])); TAG=sys.argv[2]; PREV='prev' in sys.argv; RAW='raw' in sys.argv; VSRC=OUT+('/video_ham_raw.mp4' if RAW else '/video_bt.mp4')
TL=json.load(open(OUT+'/timeline.json')); L={p['label']:p for p in TL}
TOT=TL[-1]['T1']+C.get('tail',0.0)
FD='/usr/share/fonts/opentype/inter/'
def ts(t): t=max(t,0); return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
# ---------- kelime zamanları: son sesin whisper dökümü ile senaryo metnini hizala
WJ=OUT+'/ww.json'
if 'retr' in sys.argv or not __import__('os').path.exists(WJ):
    from faster_whisper import WhisperModel
    a,sr=sf.read(OUT+('/ses_raw.wav' if RAW else '/ses_ham.wav')); a=np.interp(np.arange(0,len(a),sr/16000),np.arange(len(a)),a).astype(np.float32)
    m=WhisperModel('mobiuslabsgmbh/faster-whisper-large-v3-turbo',device='cpu',compute_type='int8',cpu_threads=4)
    segs,_=m.transcribe(a,language='tr',word_timestamps=True,beam_size=5,condition_on_previous_text=False)
    json.dump([[w.start,w.end,w.word.strip()] for s in segs for w in s.words],open(WJ,'w'),ensure_ascii=False)
WW=json.load(open(WJ))
def norm(s): return re.sub(r"[^a-zçğıöşü0-9]","",s.replace('I','ı').replace('İ','i').lower())
SW=[]  # (kelime, parça etiketi)
for p in C['pieces']:
    for w in p['text'].split(): SW.append([w,p['label']])
# whisper birleşik kelimeleri ("Coca -Cola 'nın") birleştir
WM=[]
for s,e,w in WW:
    if WM and (w.startswith("'") or w.startswith('-')): WM[-1][1]=e; WM[-1][2]+=w; continue
    WM.append([s,e,w])
A_=[norm(w) for w,_ in SW]; B_=[norm(w[2]) for w in WM]
sm=difflib.SequenceMatcher(None,A_,B_,autojunk=False); T=[None]*len(SW)
for blk in sm.get_matching_blocks():
    for k in range(blk.size): T[blk.a+k]=WM[blk.b+k][0]
for i,(w,lab) in enumerate(SW):   # eşleşmeyenler: parça sınırları içinde ara değer
    if T[i] is None:
        j=i-1
        while j>=0 and T[j] is None: j-=1
        k=i+1
        while k<len(SW) and T[k] is None: k+=1
        t0=T[j] if j>=0 else L[lab]['T0']; t1=T[k] if k<len(SW) else L[lab]['T1']
        T[i]=t0+(t1-t0)*(i-j)/(k-j)
for i,(w,lab) in enumerate(SW): T[i]=min(max(T[i],L[lab]['T0']),L[lab]['T1']-0.05)
# ---------- altyazı: tek satır, kelimeler tek tek gelip yan yana birikir
FS=C.get('subfs',84); SUBY=C.get('suby',1548); MAXW=800
fnt=ImageFont.truetype(FD+'InterDisplay-ExtraBold.otf',round(FS*2048/(1984+494)))
SP=-0.006*FS
def wlen(s): return fnt.getlength(s)+SP*len(s)
ORANGE='&H002A5DE8&'; OR=set(C.get('orange',[]))
# cümlelere ayır, her cümleyi dengeli satırlara böl (tek kelime kalmasın, virgülde bölmeyi tercih et)
sents=[];cur=[]
for i,(w,lab) in enumerate(SW):
    if lab in C.get('nosub',[]):
        if cur: sents.append(cur); cur=[]
        continue
    cur.append(i)
    if w[-1] in '.?!': sents.append(cur); cur=[]
if cur: sents.append(cur)
lines=[]
for st in sents:
    n=len(st); tw=wlen(' '.join(SW[k][0] for k in st)); kmin=max(1,-(-int(tw)//MAXW))
    best=None
    for K in range(kmin,kmin+4):
        if best is not None and K>kmin+1: break
        tgt=tw/K
        # DP
        INF=1e18; dp=[[INF,None] for _ in range(n+1)]; dp[0]=[0,None]
        cnt=[[INF]*(K+1) for _ in range(n+1)]; cnt[0][0]=0; par={}
        for j in range(1,n+1):
            for i in range(j):
                lw=wlen(' '.join(SW[k][0] for k in st[i:j]))
                if lw>MAXW and j-i>1: continue
                c=(lw-tgt)**2/1000
                if j-i==1 and n>1: c+=400
                if j<n and SW[st[j-1]][0][-1] in ',': c-=60
                if j<n and SW[st[j-1]][0][-1] not in ',' and SW[st[j]][1]!=SW[st[j-1]][1]: c-=20
                for q in range(K):
                    if cnt[i][q]+c<cnt[j][q+1]: cnt[j][q+1]=cnt[i][q]+c; par[(j,q+1)]=i
        if cnt[n][K]<INF and (best is None or cnt[n][K]<best[0]):
            br=[];j=n;q=K
            while j>0: i=par[(j,q)]; br.append(st[i:j]); j=i; q-=1
            best=(cnt[n][K],br[::-1])
    lines+=best[1]
ev=[]
for li,ln in enumerate(lines):
    lab=SW[ln[-1]][1]; t0=T[ln[0]]-0.03; endw=min(T[ln[-1]]+0.55, L[lab]['T1']+0.25)
    if li+1<len(lines):
        nx=T[lines[li+1][0]]-0.03; endw=nx if nx-endw<0.5 else min(max(endw,T[ln[-1]]+0.3),nx)
    else: endw=TOT-0.3
    parts=[]
    for k in ln:
        w=SW[k][0]; col=ORANGE if w in OR else '&HFFFFFF&'; d=int((T[k]-0.03-t0)*1000)
        parts.append(f"{{\\1c{col}\\alpha&HFF&\\t({d},{d+90},\\alpha&H00&)}}{w}")
    ev.append(f"Dialogue: 0,{ts(t0)},{ts(endw)},Sub,,0,0,0,,{{\\an2\\pos(560,{SUBY})\\fad(0,80)}}"+' '.join(parts))
SUBS=[[T[l[0]],T[l[-1]],' '.join(SW[k][0] for k in l)] for l in lines]
# ---------- rakamlar
VF=[]; SFX=[]
def wt(lab,word):
    for i,(w,l) in enumerate(SW):
        if l==lab and w.startswith(word): return T[i]
    return L[lab]['T0']
WC='\\1c&HFFFFFF&'
for n in C.get('numbers',[]):
    a=wt(n['label'],n['word'])-n.get('pre',0.1)
    b=(L[n['to']]['T1']-0.1) if 'to' in n else a+n['dur']
    n['a'],n['b']=a,b; SFX.append(['pop',a-0.02])
    if n['type']=='g8':
        VF.append(('g8',L[n['bgfrom']]['T0'] if 'bgfrom' in n else a,b))
        ev.append(f"Dialogue: 2,{ts(a+0.05)},{ts(b-0.05)},Big,,0,0,0,,{{\\an5\\pos(540,820)\\fad(150,180)\\fscx85\\fscy85\\t(0,180,\\fscx100\\fscy100)}}{n['big']}")
        ev.append(f"Dialogue: 2,{ts(a+0.18)},{ts(b-0.05)},BigS,,0,0,0,,{{\\an5\\pos(540,1000)\\fad(150,180)}}{n['small']}")
    else:
        ev.append(f"Dialogue: 2,{ts(a)},{ts(b)},Side,,0,0,0,,{{\\an5\\pos(540,250)\\fad(140,180){WC if n.get('white') else ''}\\fscx88\\fscy88\\t(0,160,\\fscx100\\fscy100)}}{n['big']}")
        ev.append(f"Dialogue: 2,{ts(a+0.12)},{ts(b)},SideS,,0,0,0,,{{\\an5\\pos(540,352)\\fad(140,180)}}{n['small']}")
# ---------- efektli seri başlığı + Coca-Cola görselleri (RGBA klipler)
import broll
OV=[]   # (dosya, başlangıç, x, y)
tt=C.get('title')
if tt:
    a=L[tt['label']]['T0']+tt['off']; b=L[tt['label']]['T1']+tt['ext']
    f,_=broll.title(OUT+'/title.mov',b-a,width=tt.get('width',980)); OV.append((f,a,0,tt.get('y',40))); SFX.append(['whoosh',a-0.1])
for st in C.get('stills',[]):
    a=wt(st['label'],st['word'])-st.get('pre',0.08); b=(L[st['to']]['T1']+st.get('post',0.1)) if 'to' in st else a+st['dur']
    if st['type']=='full':
        f=broll.fullscreen_still(st['src'],OUT+f"/st_{st['label']}.mov",b-a,credit=st.get('credit')); OV.append((f,a,0,0))
    else:
        f,(w,h)=broll.card(st['src'],OUT+f"/st_{st['label']}.mov",b-a,width=st.get('width',820),credit=st.get('credit'))
        OV.append((f,a,(1080-w)//2,st.get('bottom',1478)-h)); SFX.append(['pop',a-0.02])
hk=C.get('hook')
if hk:
    b=L[hk['to']]['T0']+L[hk['to']].get('j',0)-0.01; fn=OUT+'/hook.mov'
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-loop','1','-t',f'{b:.3f}','-r','30','-i',hk['png'],'-c:v','qtrle','-pix_fmt','argb',fn],check=True)
    OV.append((fn,0.0,0,hk.get('y',190)))
for ph in C.get('photos',[]):
    a=wt(ph['label'],ph['word'])-0.06; b=(L[ph['to']]['T1']+ph.get('post',0.05))
    its=[]
    for it in ph['items']:
        it=dict(it); it['t0']=max(0.0,wt(it['label'],it['word'])-0.06-a) if 'word' in it else 0.0; its.append(it)
    fn=OUT+f"/ph_{ph['label']}.mov"
    if ph['mode']=='slides': broll.photo_slides(fn,b-a,its)
    else: broll.polaroids(fn,b-a,its)
    OV.append((fn,a,0,0))
    if ph.get('credit'): ev.append(f"Dialogue: 1,{ts(a+0.1)},{ts(b)},Cred,,0,0,0,,{{\\an8\\pos(540,{ph.get('cy',230)})\\fad(150,150)}}{ph['credit']}")
CL=[]
for cl in C.get('clips',[]):
    if 'word' in cl: a=wt(cl['label'],cl['word'])-0.08; b=L[cl['to']]['T1']+cl.get('post',0.1)
    else: a=L[cl['label']]['T0']-0.05; b=L[cl.get('to',cl['label'])]['T1']+0.1
    CL.append((cl,a,b))
    if cl.get('mode')=='card':
        w=cl['width']; h=int(cl['crop'][3]*w/cl['crop'][2])//2*2; cl['wh']=(w,h); cl['xy']=((1080-w)//2,cl.get('bottom',1470)-h)
        m=Image.new('L',(w,h),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),32,fill=255); m.save(OUT+f"/cardmask_{cl['label']}.png")
        fr=Image.new('RGBA',(w+80,h+80),(0,0,0,0)); sh=Image.new('RGBA',fr.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((40,52,40+w,52+h),32,fill=(0,0,0,140)); sh=sh.filter(ImageFilter.GaussianBlur(16))
        fr.alpha_composite(sh); Image.new('RGBA',(w,h)); ImageDraw.Draw(fr).rounded_rectangle((40,40,40+w-1,40+h-1),32,outline=(255,255,255,235),width=5); fr.save(OUT+f"/cardframe_{cl['label']}.png")
        if cl.get('credit'): ev.append(f"Dialogue: 1,{ts(a+0.1)},{ts(b)},Cred,,0,0,0,,{{\\an3\\pos({cl['xy'][0]+w-20},{cl['xy'][1]+h-14})\\fs26\\fad(150,150)}}{cl['credit']}")
    elif cl.get('credit'): ev.append(f"Dialogue: 1,{ts(a)},{ts(b)},Cred,,0,0,0,,{{\\an8\\pos(540,120)\\fad(150,150)}}{cl['credit']}")
ass=f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Inter Display ExtraBold,{FS},&H00FFFFFF,&H00FFFFFF,&H46000000,&H78000000,0,0,0,0,100,100,{SP:.1f},0,1,4,2.5,1,0,0,0,1
Style: Big,Inter Display ExtraBold,230,&H002A5DE8,&H00FFFFFF,&H50000000,&H64000000,0,0,0,0,100,100,-9,0,1,0,6,5,0,0,0,1
Style: BigS,Inter Display Bold,70,&H00FFFFFF,&H00FFFFFF,&H50000000,&H64000000,0,0,0,0,100,100,-1.5,0,1,0,3,5,0,0,0,1
Style: Side,Inter Display ExtraBold,124,&H002A5DE8,&H00FFFFFF,&H5A000000,&H50000000,0,0,0,0,100,100,-4.5,0,1,3,4,5,0,0,0,1
Style: SideS,Inter Display Bold,58,&H00FFFFFF,&H00FFFFFF,&H5A000000,&H50000000,0,0,0,0,100,100,-1,0,1,2.5,3,5,0,0,0,1
Style: Cred,Inter Display SemiBold,32,&H00FFFFFF,&H00FFFFFF,&H64000000,&H50000000,0,0,0,0,100,100,0,0,1,2,1,8,0,0,0,1\nStyle: Rib,Inter Display ExtraBold,10,&H002A5DE8,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: RibT,Inter Display Black,76,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,-2.5,0,1,0,2,5,0,0,0,1
Style: RibS,Inter Display SemiBold,58,&H00DDF0FF,&H00FFFFFF,&H5A000000,&H50000000,0,0,0,0,100,100,6,0,1,0,0,5,0,0,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""+"\n".join(ev)+"\n"
open(OUT+'/alt2.ass','w').write(ass)
# ---------- video katmanları
cmd=['ffmpeg','-nostdin','-v','error','-y','-i',VSRC,'-i',OUT+('/ses_raw.wav' if RAW else '/ses_ham.wav')]
GR=open(OUT+'/grade.txt').read().strip() or 'null'
fc=[f"[0:v]{GR}[gr]"];base='gr';ins=2;k=0
for kind,a,b in VF:   # G8: arkada sen, bulanık ve karartılmış
    fc.append(f"[{base}]split[gs{k}][gd{k}];[gd{k}]trim=start={a:.3f}:end={b:.3f},setpts=PTS-STARTPTS,gblur=sigma=14,eq=brightness=-0.30:saturation=0.75,format=yuva420p,fade=in:st=0:d=0.2:alpha=1,fade=out:st={b-a-0.2:.3f}:d=0.2:alpha=1,setpts=PTS+{a:.3f}/TB[g8{k}];[gs{k}][g8{k}]overlay=enable='between(t,{a:.3f},{b:.3f})':eof_action=pass[b{k}]")
    base=f'b{k}';k+=1
gl=C.get('globe')
if gl:
    a=L[gl['label']]['T0']+gl['off']; b=L[gl['label']]['T1']+gl['ext']; D=740; cx,by=540,1700
    # masaya oturma gölgesi
    sh=Image.new('RGBA',(1080,1920),(0,0,0,0)); dr=ImageDraw.Draw(sh); dr.ellipse((cx-D*0.42,by-38,cx+D*0.42,by+22),fill=(20,8,4,150)); sh=sh.filter(ImageFilter.GaussianBlur(22)); sh.save(OUT+'/globe_shadow.png')
    cmd+=['-loop','1','-t',f'{b-a+0.4:.2f}','-i',OUT+'/globe_shadow.png','-stream_loop','-1','-t',f'{b-a+0.4:.2f}','-i','/home/user/work/dunya/globe.mov']
    fc.append(f"[{ins}:v]format=rgba,fade=in:st=0:d=0.3:alpha=1,fade=out:st={b-a-0.25:.2f}:d=0.25:alpha=1,setpts=PTS+{a:.3f}/TB[gsh];[{base}][gsh]overlay=0:0:enable='between(t,{a:.3f},{b:.3f})':eof_action=pass[bg1]")
    fc.append(f"[{ins+1}:v]fps=30,format=rgba,fade=in:st=0:d=0.25:alpha=1,fade=out:st={b-a-0.25:.2f}:d=0.25:alpha=1,setpts=PTS+{a:.3f}/TB,scale=w='{D}*(0.82+0.18*min(1,(t-{a:.3f})/0.3))':h=-1:eval=frame[glb];[bg1][glb]overlay=x='{cx}-w/2':y='{by}-h':enable='between(t,{a:.3f},{b:.3f})':eof_action=pass[bg2]")
    base='bg2'; ins+=2
for j,(cl,a,b) in enumerate(CL):
    cmd+=['-ss',f"{cl['ss']:.2f}",'-t',f'{b-a:.2f}','-i',cl['src']]
    if cl.get('mode')=='card':
        (w,h),(x,y)=cl['wh'],cl['xy']; cx,cy,cw,ch=cl['crop']
        cmd+=['-loop','1','-t',f'{b-a:.2f}','-i',OUT+f"/cardmask_{cl['label']}.png",'-loop','1','-t',f'{b-a:.2f}','-i',OUT+f"/cardframe_{cl['label']}.png"]
        fc.append(f"[{ins}:v]crop={cw}:{ch}:{cx}:{cy},scale={w}:{h},fps=30,format=rgba[cv{j}];[{ins+1}:v]format=gray,scale={w}:{h}[cm{j}];[cv{j}][cm{j}]alphamerge[ca{j}];[{ins+2}:v]format=rgba[cf{j}];[cf{j}][ca{j}]overlay=40:40:shortest=1,format=rgba,fade=in:st=0:d=0.18:alpha=1,fade=out:st={b-a-0.2:.2f}:d=0.2:alpha=1,setpts=PTS-STARTPTS+{a:.3f}/TB[cc{j}];[{base}][cc{j}]overlay={x-40}:{y-40}:eof_action=pass[cb{j}]"); base=f'cb{j}'; ins+=3; SFX.append(['pop',a-0.02]); continue
    fc.append(f"[{ins}:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,format=yuva420p,fade=in:st=0:d=0.15:alpha=1,fade=out:st={b-a-0.15:.2f}:d=0.15:alpha=1,setpts=PTS-STARTPTS+{a:.3f}/TB[cl{j}];[{base}][cl{j}]overlay=0:0:eof_action=pass[cb{j}]"); base=f'cb{j}'; ins+=1
for j,(f,a,x,y) in enumerate(OV):
    cmd+=['-i',f]
    fc.append(f"[{ins}:v]setpts=PTS+{a:.3f}/TB[ov{j}];[{base}][ov{j}]overlay={x}:{y}:eof_action=pass[ob{j}]"); base=f'ob{j}'; ins+=1
fc.append(f"[{base}]subtitles={OUT}/alt2.ass:fontsdir={FD},format=yuv420p[v]")
# ---------- SFX
sr=48000; VOL={'click':0.55,'pop':0.40,'whoosh':0.22}
sx=np.zeros(int((TOT+2)*sr))
for nm,t in SFX:
    x,r=sf.read(f'{SK}/sfx/{nm}.wav')
    if x.ndim>1: x=x.mean(1)
    if r!=sr: x=np.interp(np.arange(0,len(x),r/sr),np.arange(len(x)),x)
    x=x/np.abs(x).max()*VOL[nm]; i=int(max(0,t)*sr); sx[i:i+len(x)]+=x[:len(sx)-i]
sf.write(OUT+'/sfx.wav',sx,sr)
cmd+=['-i',OUT+'/sfx.wav']
# ---------- ses: "yayın" tonu – yakın mikrofon tokluğu, oda sesini azalt, kulak tırmalamasın
CH=("highpass=f=65,afftdn=nr=6:nf=-50,"
    "equalizer=f=130:t=q:w=0.8:g=5,equalizer=f=220:t=q:w=1.0:g=2.5,equalizer=f=420:t=q:w=1.2:g=-2.5,"
    "equalizer=f=1400:t=q:w=1.0:g=-2,equalizer=f=2600:t=q:w=1.4:g=-1.5,equalizer=f=4500:t=q:w=1.2:g=1,"
    "equalizer=f=7500:t=q:w=1.2:g=-2.5,highshelf=f=11000:g=1.5,"
    "acompressor=threshold=-28dB:ratio=3:attack=8:release=160:makeup=2:knee=6,"
    "acompressor=threshold=-20dB:ratio=2.5:attack=3:release=90:makeup=2:knee=4,deesser=i=0.5,asoftclip=type=atan:threshold=0.9")
DK=''.join(f",volume='1-{1-10**(g/20):.3f}*clip((t-{a:.2f})/0.08,0,1)*clip(({b:.2f}-t)/0.08,0,1)':eval=frame" for a,b,g in C.get('duck',[]))
AG=f"aformat=sample_rates=48000:channel_layouts=stereo,{CH}{DK}[vo];[FX]aformat=sample_rates=48000:channel_layouts=stereo[fx];[vo][fx]amix=inputs=2:normalize=0:duration=first,afade=t=out:st={TOT-0.35:.2f}:d=0.35"
# 1. geçiş: ölç (sabit kazanç için)
import re as _re
if not RAW:
    r=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-i',OUT+'/ses_ham.wav','-i',OUT+'/sfx.wav','-filter_complex','[0:a]'+AG.replace('[FX]','[1:a]')+',loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr
    M=json.loads(r[r.rindex('{'):r.rindex('}')+1])
    LN=f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={M['input_i']}:measured_TP={M['input_tp']}:measured_LRA={M['input_lra']}:measured_thresh={M['input_thresh']}:offset={M['target_offset']}:linear=true"
    PG=C.get('post_gain',[])
    if PG:
        seg='+'.join(f"between(t,{a:.2f},{b:.2f}-0.0001)*({ga}+({gb}-({ga}))*(t-{a:.2f})/{max(b-a,1e-3):.3f})" for (a,ga),(b,gb) in zip(PG,PG[1:]))
        LN+=f",volume='pow(10,({seg})/20)':eval=frame,alimiter=limit=0.84:attack=2:release=60:level=false"
VOICE='voice' in sys.argv
if RAW and VOICE:
    VC=CH.replace('afftdn=nr=6:nf=-50','afftdn=nr=10:nf=-48:tn=1')
    VA=f"aformat=sample_rates=48000:channel_layouts=stereo,{VC},afade=t=out:st={TOT-0.35:.2f}:d=0.35"
    r=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-i',OUT+'/ses_raw.wav','-af',VA+',loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr
    M=json.loads(r[r.rindex('{'):r.rindex('}')+1])
    fc.append("[1:a]"+VA+f",loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={M['input_i']}:measured_TP={M['input_tp']}:measured_LRA={M['input_lra']}:measured_thresh={M['input_thresh']}:offset={M['target_offset']}:linear=true[a]")
else:
 fc.append('[1:a]aformat=sample_rates=48000:channel_layouts=stereo[a]' if RAW else "[1:a]"+AG.replace('[FX]',f'[{ins}:a]')+","+LN+"[a]")
q=['-crf','24','-preset','veryfast'] if PREV else ['-crf','18','-preset','medium']
cmd+=['-filter_complex',';'.join(fc),'-map','[v]','-map','[a]','-t',f'{TOT:.3f}','-c:v','libx264',*q,'-r','30','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',f'{OUT}/{TAG}.mp4']
subprocess.run(cmd,check=True)
json.dump({'subs':SUBS,'sfx':SFX,'numbers':C.get('numbers',[])},open(OUT+f'/{TAG}_events.json','w'),ensure_ascii=False)
print('ok',TAG,round(TOT,2))
