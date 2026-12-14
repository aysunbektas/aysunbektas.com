# Seri bölümleri: tam videoyu 4. maddeden böler, G8 seri ekranlarını (bulanık arka plan + büyük yazı) ekler.
# Kullanım: python3 parts.py FULL.mp4 [outro_voice.wav] [intro2_voice.wav]
import json,subprocess,sys,os,re
sys.path.insert(0,os.path.dirname(__file__))
from rz import layout,fit_fs
A='/tmp/claude-0/s/797914534803/scratchpad/ai/'
SK='/home/user/aysunbektas.com/.claude/skills/video-kurgu/assets/'
EM=2048/(1984+494)
FULL=sys.argv[1]; V_OUT=sys.argv[2] if len(sys.argv)>2 else None; V_IN2=sys.argv[3] if len(sys.argv)>3 else None
P=json.load(open(A+'plan.json')); TL=json.load(open(A+'timeline.json')); ST=TL['starts']; DU=TL['durs']
def ust(i): return ST[[k for k,p in enumerate(P) if p['id']==i][0]]
TOT=ST[-1]+DU[-1]
Q_CUT=round(ust('2')+0.02,3); P1_END=round(ust('29')-0.02,3)
W=os.path.join(A,'parts'); os.makedirs(W,exist_ok=True)
VOICE=open(A+'code/chain.txt').read().strip()+",rubberband=pitch=0.971:formant=preserved:pitchq=quality,equalizer=f=190:t=q:w=0.9:g=3,equalizer=f=3200:t=q:w=1.4:g=-1.5,highshelf=f=9000:g=0.5,acompressor=threshold=-22dB:ratio=2.5:attack=12:release=140:makeup=1.5,asoftclip=type=tanh"
MATCH='equalizer=f=350:t=q:w=1:g=1.4,equalizer=f=1500:t=q:w=1:g=-1.4,equalizer=f=3000:t=q:w=1:g=-4,equalizer=f=6000:t=q:w=1:g=-3,highshelf=f=10000:g=-2.5,'
HEAD=open(A+'final.ass').read().split('[Events]')[0]+"[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
WHITE="&H00FFFFFF"; ORANGE="&H002A5DE8"
def ts(t): t=max(t,0); return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
def low(x): return x.replace('I','ı').replace('İ','i').lower()
def run(c): subprocess.run(c,check=True)
def ev_line(txt,fs,x,y,t,b,key,ly=7):
    st=f"\\an7\\fnInter Display ExtraBold\\b0\\fs{fs}\\fsp{-0.045*fs:.1f}"
    pop="\\fscx110\\fscy110\\t(0,170,\\fscx100\\fscy100)" if key else ""
    col=f"\\1c{ORANGE}\\bord4\\3c&H00FFFFFF&" if key else "\\1c&H00FFFFFF&\\bord0"
    return [f"Dialogue: {ly-1},{ts(t)},{ts(b)},Base,,0,0,0,,{{\\move({x+4},{y+53},{x+4},{y+7},0,200){st}\\bord0\\shad0\\1c&H000000&\\1a&H40&\\blur12\\alpha&HFF&\\t(0,110,\\alpha&H40&){pop}\\fad(0,160)}}{txt}",
            f"Dialogue: {ly},{ts(t)},{ts(b)},Base,,0,0,0,,{{\\move({x},{y+46},{x},{y},0,200){st}{col}\\shad0\\alpha&HFF&\\t(0,110,\\alpha&H00&)\\blur8\\t(0,200,\\blur0){pop}\\fad(0,160)}}{txt}"]
TYPED=[]  # Aysun'un klavye sesi için: (kart, başlangıç, bitiş, metin)
def typed(txt,t0,cps=0.035):
    # her harf sırayla görünür; boşluk ve harf yeri sabit kalır
    out=''; t=0
    for ch in txt:
        ms=int(t*1000); out+=f"{{\\alpha&HFF&\\t({ms},{ms+1},\\alpha&H00&)}}"+ch; t+=cps if ch!=' ' else cps*0.6
    return out,t0+t
def kulisi(t0,dur,x,y,an=8):
    return f"Dialogue: 8,{ts(t0)},{ts(dur)},Base,,0,0,0,,{{\\an{an}\\pos({x},{y})\\fnInter Display\\b0\\fs42\\fsp30\\1c&H00FFFFFF&\\bord0\\shad2\\4c&H000000&\\4a&H60&\\alpha&HFF&\\blur10\\t(0,450,\\fsp7\\blur0\\alpha&H00&)\\fad(0,150)}}PAZARLAMA KULİSİ"
def label_typed(dur,part,name):
    ev=[kulisi(0,dur,497,300)]   # GÜVENLİ ALAN: üst ≥ 270, merkez (114+880)/2
    t1,e1=typed('2027 Pazarlama Trendleri',0.45); TYPED.append((name,0.45,e1,'2027 Pazarlama Trendleri'))
    ev.append(f"Dialogue: 8,{ts(0.45)},{ts(dur)},Base,,0,0,0,,{{\\an8\\pos(497,355)\\fnInter Display ExtraBold\\b0\\fs64\\fsp-2\\1c&H00FFFFFF&\\bord0\\shad2\\4c&H000000&\\4a&H60&\\fad(0,150)}}"+t1)
    t2,e2=typed(f'PART {part}',e1+0.1,0.07); TYPED.append((name,e1+0.1,e2,f'PART {part}'))
    ev.append(f"Dialogue: 9,{ts(e1+0.1)},{ts(dur)},Base,,0,0,0,,{{\\an8\\pos(497,440)\\fnInter Display ExtraBold\\b0\\fs92\\fsp2\\1c{ORANGE}\\bord5\\3c&H00FFFFFF&\\shad0\\fad(0,150)}}"+t2)
    return ev
def label(dur,part):
    # üstte seri etiketi: PAZARLAMA KULİSİ · 2027 PAZARLAMA TRENDLERİ + PART n rozeti
    return [f"Dialogue: 8,{ts(0)},{ts(dur)},Base,,0,0,0,,{{\\an8\\pos(497,300)\\fnInter Display\\b0\\fs40\\fsp6\\1c&H00FFFFFF&\\bord0\\shad2\\4c&H000000&\\4a&H60&\\fad(150,150)}}PAZARLAMA KULİSİ",
            f"Dialogue: 8,{ts(0)},{ts(dur)},Base,,0,0,0,,{{\\an8\\pos(497,355)\\fnInter Display ExtraBold\\b0\\fs64\\fsp-2\\1c&H00FFFFFF&\\bord0\\shad2\\4c&H000000&\\4a&H60&\\fad(150,150)}}2027 Pazarlama Trendleri",
            f"Dialogue: 9,{ts(0.15)},{ts(dur)},Base,,0,0,0,,{{\\an8\\pos(497,440)\\fnInter Display ExtraBold\\b0\\fs92\\fsp2\\1c{ORANGE}\\bord5\\3c&H00FFFFFF&\\shad0\\fscx125\\fscy125\\t(0,170,\\fscx100\\fscy100)\\fad(60,150)}}PART {part}"]
def bg(src_t,dur,out):
    run(['ffmpeg','-v','error','-y','-ss',str(src_t),'-t',str(dur),'-i',A+'kaba_rt.mov','-vf','gblur=sigma=42,eq=brightness=-0.13:saturation=0.75,fps=30,format=yuv420p','-an','-c:v','libx264','-crf','14',out])
def make_card(name,src_t,dur,ass_events,audio_filter_inputs):
    b=f'{W}/{name}_bg.mp4'; bg(src_t,dur,b)
    a=f'{W}/{name}.ass'; open(a,'w').write(HEAD+'\n'.join(ass_events)+'\n')
    cmd=['ffmpeg','-v','error','-y','-i',b]
    fc=[f"[0:v]ass={a}:fontsdir=/usr/share/fonts/opentype/inter[v]"]
    ins=1; mix=[]
    for f,delay,vol in audio_filter_inputs:
        cmd+=['-i',f]; mix.append(f'm{ins}')
        fc.append(f"[{ins}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={vol},adelay={int(delay*1000)}|{int(delay*1000)}[m{ins}]"); ins+=1
    fc.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{dur}[sil]")
    fc.append(f"[sil]"+''.join(f'[{m}]' for m in mix)+f"amix=inputs={len(mix)+1}:normalize=0:duration=first,alimiter=limit=0.89[a]")
    cmd+=['-filter_complex',';'.join(fc),'-map','[v]','-map','[a]','-c:v','libx264','-crf','14','-preset','medium','-r','30','-c:a','aac','-b:a','192k','-ar','48000',f'{W}/{name}.mp4']
    run(cmd); return f'{W}/{name}.mp4'
ZIL=A+'sfx/opt/2_daktilo_zili_lv.wav'; WH=SK+'sfx/whoosh.wav'
# ---- PART 1 kartı (konuşmasız, 1,6 sn)
def card_part1():
    ev=[kulisi(0,9,90,560,an=7)]
    t=0.45; y=640
    def tline(txt,fs,col,t,y,bord=''):
        tt,e=typed(txt,t); TYPED.append(('card_p1',t,e,txt))
        ev.append(f"Dialogue: 8,{ts(t)},{ts(9)},Base,,0,0,0,,{{\\an7\\pos(90,{y})\\fnInter Display ExtraBold\\b0\\fs{fs}\\fsp{-0.04*fs:.1f}\\1c{col}{bord}\\shad2\\4c&H000000&\\4a&H70&\\fad(0,150)}}"+tt)
        return e
    e=tline('2027 Pazarlama',118,WHITE,t,y); e=tline('Trendleri',118,WHITE,e+0.05,y+122)
    e=tline('PART 1',190,ORANGE,e+0.12,y+258,'\\bord6\\3c&H00FFFFFF&')
    e=tline('Yapay zekâ çağında',84,WHITE,e+0.15,y+478); e=tline('markalar nasıl',84,WHITE,e+0.03,y+568)
    e=tline('ayrışacak?',84,ORANGE,e+0.03,y+658)
    D=round(e+0.9,2)
    ev=[x.replace(ts(9),ts(D)) for x in ev]
    return make_card('card_p1',Q_CUT,D,ev,[])
# ---- sesli kart (Part 1 kapanışı / Part 2 açılışı)
KEYS=('vaselin','fiziksel','takipte','ayrışacak','ikinci','dört','part')
# telefon kaydı zincirden sonra videodan kalın çıkıyor: kart başına ölçülerek ayarlanmış bas düzeltmesi
POST={'intro2':(-4,-2.5),'outro1':(-8,-5),'close':(-4,-2.5)}
def post_eq(name): g1,g2=POST.get(name,(0,0)); return f',equalizer=f=140:t=q:w=1.0:g={g1},equalizer=f=320:t=q:w=1.0:g={g2}'
def voice_card(name,wav,part,src_t):
    pv=f'{W}/{name}_voice.wav'
    mw=A+f'am/{name}_m.wav'   # vmatch.py: video sesine ölçülerek eşitlenmiş kayıt (spektrum + oda + seviye)
    if os.path.exists(mw): run(['ffmpeg','-v','error','-y','-i',mw,'-ar','48000','-ac','2',pv])
    else: run(['ffmpeg','-v','error','-y','-i',wav,'-af',MATCH+VOICE+post_eq(name)+',loudnorm=I=-14:TP=-1.5:LRA=8','-ar','48000','-ac','2',pv])
    dur=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',pv],capture_output=True,text=True).stdout)+0.4
    # kelime zamanları
    j=A+f'vo/{name}_words.json'   # ham kayıttan düzeltilmiş kelimeler (birleştirilmiş zaman çizelgesi)
    Wd=[[w[0]+0.2,w[1]+0.2]+w[2:] for w in json.load(open(j))]
    ev=label_typed(dur,part,name)
    # cümle/duraklama bloklarına böl, her blok ortada büyük yazı
    blocks=[];cur=[]
    for w in Wd:
        if cur and (w[0]-cur[-1][1]>0.6 or re.search(r'[.?!]$',cur[-1][2].strip())): blocks.append(cur); cur=[]
        cur.append(w)
    if cur: blocks.append(cur)
    for bi,bl in enumerate(blocks):
        t1=blocks[bi+1][0][0]-0.06 if bi+1<len(blocks) else dur
        FIXW={'vazelinin':"Vaselin'in",'kulesinde':"Kulisi'nde",'kulisinde':"Kulisi'nde"}
        words=[(FIXW.get(low(w[2].strip(' ,.')),w[2].strip(' ,.')),w[0]) for w in bl]
        lines=[];i=0
        while i<len(words):
            txt,t=words[i]; j_=i+1
            while j_<len(words) and len((txt+' '+words[j_][0]).split())<=2 and fit_fs(txt+' '+words[j_][0],740,EM)>=100: txt+=' '+words[j_][0]; j_+=1
            lines.append((txt,t,1 if any(low(x).startswith(KEYS) for x in txt.split()) else 0)); i=j_
        pages=[];pg=[]
        for L in lines:
            _,h=layout(pg+[L],124,740,0,EM,hi=170)
            if h>880 and pg: pages.append(pg); pg=[L]
            else: pg.append(L)
        if pg: pages.append(pg)
        for pi,pg in enumerate(pages):
            pb=pages[pi+1][0][1]-0.06 if pi+1<len(pages) else t1
            _,h=layout(pg,124,740,0,EM,hi=170)
            items,_=layout(pg,124,740,int(min(max(1040-h/2,580),1505-h)),EM,hi=170)
            for txt,fs,x,y,t,key in items: ev+=ev_line(txt,fs,x,y,t,pb,key)
    return make_card(name,src_t,dur,ev,[(pv,0.2,1.0)])
def seg(t0,t1,out):
    run(['ffmpeg','-v','error','-y','-ss',str(t0),'-t',str(round(t1-t0,3)),'-i',FULL,'-c:v','libx264','-crf','14','-preset','medium','-r','30','-c:a','aac','-b:a','192k','-ar','48000','-af',f'afade=t=in:d=0.02,afade=t=out:st={round(t1-t0-0.04,3)}:d=0.04',out]); return out
def concat(files,out):
    cmd=['ffmpeg','-v','error','-y']
    for f in files: cmd+=['-i',f]
    n=len(files); fc=''.join(f'[{i}:v]settb=AVTB,fps=30,format=yuv420p[v{i}];[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo[a{i}];' for i in range(n))+''.join(f'[v{i}][a{i}]' for i in range(n))+f'concat=n={n}:v=1:a=1[v][a]'
    run(cmd+['-filter_complex',fc,'-map','[v]','-map','[a]','-c:v','libx264','-preset','slow','-crf','14','-maxrate','18M','-bufsize','36M','-c:a','aac','-b:a','192k','-movflags','+faststart',out])
if __name__=='__main__':
    print('Q_CUT',Q_CUT,'P1_END',P1_END,'TOT',TOT)
    c1=card_part1()
    s1=seg(0,Q_CUT,f'{W}/s1a.mp4'); s2=seg(Q_CUT,P1_END,f'{W}/s1b.mp4')
    p1=[s1,c1,s2]
    if V_OUT: p1.append(voice_card('outro1',V_OUT,1,P1_END-12))
    concat(p1,A+'out/Video03_Part1.mp4')
    s3=seg(P1_END,TOT,f'{W}/s2.mp4')
    p2=([voice_card('intro2',V_IN2,2,P1_END)] if V_IN2 else [])+[s3]
    concat(p2,A+'out/Video03_Part2.mp4')
    json.dump(TYPED,open(W+'/typed.json','w'),ensure_ascii=False); print('ok')
