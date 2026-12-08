import json, subprocess, re
from PIL import ImageFont
S='/tmp/claude-0/-home-user-aysunbektas-com/7359fac8-e048-5336-a58c-069672dfdf3f/scratchpad'
SP=S+'/spot'
P=json.load(open(SP+'/pieces.json')); T=json.load(open(SP+'/timeline.json')); ST=T['starts']; DU=T['durs']
TOT=ST[-1]+DU[-1]
J={}
W=[]  # (t0,t1,text,src_file,src_t)
SEEN=set()
for i,(n,a,b,tag,*rest) in enumerate(P):
    sp=rest[1] if len(rest)>1 else 1.0
    if n not in J: J[n]=json.load(open(f'{SP}/au/{n}.json'))
    for s in J[n]:
        for w in s['words']:
            if w[1]>a+0.12 and w[0]<b-0.08 and (n,round(w[0],2)) not in SEEN:
                SEEN.add((n,round(w[0],2)))
                W.append([ST[i]+max(0,w[0]-a)/sp, ST[i]+(min(b,w[1])-a)/sp, w[2].strip(), n, w[0]])
W.sort()
def low(x): return x.replace('I','ı').replace('İ','i').lower()
FIX={'dirtecek':'dedirtecek',"rap'ten":"wrapped'ten","store'nizde":"story'nizde",'rapten':"wrapped'ten",'rap\'te':"wrapped'te",'red':'wrapped','rapt':'wrapped','matlux':'matt luhks','8':'ikizi','avustralya\'daymış':"avustralya'daymış",'tabi':'tabii','2025':'2025'}
# ekleri birleştir
M=[]
for w in W:
    t=low(w[2])
    if t.startswith("'") and M: M[-1][1]=w[1]; M[-1][2]+=t; continue
    M.append([w[0],w[1],t,w[3],w[4]])
for m in M:
    core=m[2].strip('.,?!')
    if core in FIX: m[2]=m[2].replace(core,FIX[core])
    if core=='matlux\'un': m[2]="matt luhks'un"
    if core=='rap' : m[2]='wrapped'
    if core in ("8'i","ikizi'i"): m[2]='ikizi'
def at(word,after=0):
    for m in M:
        if m[0]>=after and word in m[2]: return m
    raise Exception(word)
# ---- zamanlar
q_end=at('mıydınız')[1]; niye=at('niye')
heart=at('kişiselleştiriliyor'); wr=at("wrapped'ten")
yas=at('dinleme'); ikiz=at('ikizi'); bnm=at('benimkisi',ikiz[0]+3)
m630=at('630'); matt=at('matt'); rek=at('ilginç',matt[0])
_ci=[m for m in M if m[0]>=rek[0]-1.5 and m[0]<=rek[1]+1.5]
cok=[m for m in _ci if m[2].startswith('çok') and m[0]<rek[0]][-1]
deg=[m for m in _ci if m[2].startswith('değil') and m[0]>rek[0]][0]
mi_=[m for m in _ci if m[2].startswith('mi') and m[0]>deg[0]][0]
EVENTS=dict(q_end=q_end,niye=niye[0])
# ---- ASS
FD='/usr/share/fonts/opentype/inter/'
FONTS={"b":("Inter Display",-1,0,FD+"InterDisplay-Bold.otf",-0.035),"x":("Inter Display ExtraBold",0,0,FD+"InterDisplay-ExtraBold.otf",-0.045),"i":("Inter Display",-1,1,FD+"InterDisplay-BoldItalic.otf",-0.03)}
EM=2048/(1984+494); WHITE,ORANGE,CREAM="&H00FFFFFF","&H002A5DE8","&H00E6EFF5"
def ts(t): t=max(t,0); return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
def width(word,st,size):
    f=ImageFont.truetype(FONTS[st][3],round(size*EM)); return f.getlength(word)+FONTS[st][4]*size*len(word)
ev=[]
def word_ev(a,b,word,st,size,color,x,y):
    name,bold,ital,_,sp=FONTS[st]; sp*=size
    base=f"\\an1\\fn{name}\\b{1 if bold else 0}\\i{ital}\\fs{size}\\fsp{sp:.1f}"
    fin,fout,rise=110,90,10
    ev.append(f"Dialogue: 0,{ts(a)},{ts(b)},Base,,0,0,0,,{{{base}\\move({x+5},{y+rise+6},{x+5},{y+6},0,{fin+40})\\fad({fin},{fout})\\1c&H000000&\\1a&H50&\\blur9}}{word}")
    ev.append(f"Dialogue: 1,{ts(a)},{ts(b)},Base,,0,0,0,,{{{base}\\move({x},{y+rise},{x},{y},0,{fin+40})\\fad({fin},{fout})\\1c{color}}}{word}")
def cluster(top,end,lines,cx=540):
    y=top
    for off,words in lines:
        size=max(w[3] for w in words); y+=size*0.80
        gaps=[width(" ",w[2],w[3])*1.5 for w in words]
        total=sum(width(w[1],w[2],w[3]) for w in words)+sum(gaps[:-1])
        x=cx-total/2+off
        if x<50: x=50
        for (t,word,st,sz,col),g in zip(words,gaps):
            word_ev(t,end,word,st,sz,col,round(x),round(y+sz*0.2)); x+=width(word,st,sz)+g
S_,M_,L_,XL=62,88,120,170
KEY=['spotify','wrapped','reklam','kişiselleştiriliyor','ikizi','avustralya','romantik','matt','630','900','ilginç','emeğin','150','yüz','haber','düşünün','hikayesinde','6','merak','sohbetin','2026','akıllıca','dedirtecek']
SMALL={'bir','de','da','ki','ve','bu','şu','ama','ya','mi','mı','değil','için','o','en','çok','size','siz','ben','onun','bize','kez','gibi','göre'}
NOSHOW=[(EVENTS['q_end']-4,EVENTS['niye']-0.05),(m630[0]-0.05,min(m630[0]+5.2, at('arkasındaki')[0]-0.8)),(cok[0]-0.05,mi_[1]+0.7)]
def hidden(t): return any(a<=t<b for a,b in NOSHOW)
# kümele
words=[m for m in M if not hidden(m[0])]
cl=[];cur=[]
for m in words:
    if cur and (m[0]-cur[-1][1]>0.35 or len(cur)>=4 or re.search(r'[.?!,]$',cur[-1][2])): cl.append(cur); cur=[]
    cur.append(m)
if cur: cl.append(cur)
POPS=[]
for k,c in enumerate(cl):
    nxt=cl[k+1][0][0] if k+1<len(cl) else c[-1][1]+0.6
    end=min(nxt, c[-1][1]+1.2)
    for a,b in NOSHOW:
        if c[-1][1]<a<end: end=a
    toks=[]; key_used=False
    for m in c:
        txt=m[2].strip(',.')
        core=txt.strip('?!')
        k_=any(core.startswith(x) for x in KEY) and not key_used
        if k_: toks.append((m[0],txt,'x',XL if len(core)<=9 else L_,ORANGE)); key_used=True; POPS.append(m[0])
        elif core in SMALL: toks.append((m[0],txt,'b',S_,WHITE))
        else: toks.append((m[0],txt,'b',M_,WHITE))
    lines=[]; i=0
    while i<len(toks):
        if toks[i][3]>=L_: lines.append(toks[i:i+1]); i+=1
        else:
            j=i+1
            if j<len(toks) and toks[j][3]<L_: j+=1
            lines.append(toks[i:j]); i=j
    offs=[-30,20,60,-10]
    g7a=at('benimkisi',ikiz[0])[0]-0.1; g7b=at('söylüyor',ikiz[0])[1]+0.4
    cluster(1250 if g7a<=c[0][0]<=g7b else 230,end,[(offs[n%4],l) for n,l in enumerate(lines)])
# daktilo giriş
hook=[m for m in M if m[1]<=EVENTS['q_end']+0.01]
txt="instagram hikâyenizde\nspotify reklamını\npaylaşır mıydınız?"
t0=at('nstagram')[0]; t1=EVENTS['q_end']; n=len(txt.replace('\n',''))
chars=[]; idx=0
for ch in txt:
    if ch=='\n': chars.append(ch); continue
    chars.append(ch)
times=[t0+(t1-t0)*k/n for k in range(n)]
vis=''; k=0
mono="\\an7\\fnInter Display\\b1\\fs88\\fsp-2\\1c&H002A5DE8&\\bord7\\3c&H000000&\\3a&H70&\\blur9\\shad0"
endT=EVENTS['niye']-0.05
for ch in txt:
    if ch=='\n': vis+='\\N'; continue
    vis+=ch; a=times[k]; b=times[k+1] if k+1<n else endT; k+=1
    ev.append(f"Dialogue: 2,{ts(a)},{ts(b)},Base,,0,0,0,,{{\\pos(80,300){mono}}}{vis}{{\\alpha&HFF&}}_")
open(SP+'/keys_times.txt','w').write(' '.join(f'{times[j]:.3f}' for j,ch in enumerate(txt.replace(chr(10),'')) if ch!=' '))
# imleç yanıp söner
t=t1; on=True
while t<endT:
    b=min(endT,t+0.4)
    ev.append(f"Dialogue: 2,{ts(t)},{ts(b)},Base,,0,0,0,,{{\\pos(80,300){mono}}}{vis}{'' if on else '{\\alpha&HFF&}'}_"); on=not on; t=b
# G8 yazısı
g8a=m630[0]; g8b=min(g8a+5.2, at('arkasındaki')[0]-0.8)
ev.append(f"Dialogue: 3,{ts(g8a+0.25)},{ts(g8b)},Base,,0,0,0,,{{\\an5\\pos(540,860)\\fnInter Display ExtraBold\\fs200\\fsp-8\\1c&H002A5DE8&\\fad(250,200)}}630 milyon+")
ev.append(f"Dialogue: 3,{ts(g8a+0.6)},{ts(g8b)},Base,,0,0,0,,{{\\an5\\pos(540,1010)\\fnInter Display\\b1\\fs84\\fsp-3\\1c&H00FFFFFF&\\fad(250,200)}}kez paylaşıldı")
ev.append(f"Dialogue: 3,{ts(g8a+0.9)},{ts(g8b)},Base,,0,0,0,,{{\\an5\\pos(540,1100)\\fnInter Display\\b1\\fs50\\fsp-2\\1c&H00E6EFF5&\\fad(250,200)}}2025 wrapped · dünya genelinde")
# G14
g14a=cok[0]-0.05; g14b=mi_[1]+0.7
SH="\\bord0\\shad6\\4c&H000000&\\4a&H30&"
ev.append(f"Dialogue: 3,{ts(cok[0])},{ts(g14b)},Base,,0,0,0,,{{\\an5\\pos(540,800)\\fnInter Display ExtraBold\\fs170\\fsp-6\\1c&H00FFFFFF&{SH}\\fad(120,200)}}çok")
ev.append(f"Dialogue: 3,{ts(rek[0])},{ts(g14b)},Base,,0,0,0,,{{\\an5\\pos(540,990)\\fnInter Display ExtraBold\\fs250\\fsp-9\\1c&H002A5DE8&{SH}\\fad(120,200)}}ilginç")
ev.append(f"Dialogue: 3,{ts(deg[0])},{ts(g14b)},Base,,0,0,0,,{{\\an5\\pos(540,1180)\\fnInter Display ExtraBold\\fs170\\fsp-6\\1c&H00FFFFFF&{SH}\\fad(120,200)}}değil mi?")
hdr="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Base,Inter Display,72,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,1,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
open(SP+'/final.ass','w').write(hdr+"\n".join(ev)+"\n")
# ---- görsel olaylar (çıkış zamanı)
G=[
 dict(k='logo',a=at('spotify')[0]-0.45,b=at('spotify')[0]+2.8,img=SP+'/st/spotify_logo_sh.png',crop='scale=860:-2',w=860,cx=540,cy=1380),
 dict(k='G3',a=wr[0]+0.1,b=at('oldunuz')[1]+0.4,img=SP+'/st/sr_48.7.png',card=1,crop='crop=1320:2200:0:330,scale=470:-2,crop=470:600:0:120',w=470,cx=540,cy=1490),
 dict(k='G3',a=yas[0],b=yas[0]+4.4,vid=S+'/age/age.mov',vss=1.9,card=1,crop='crop=1320:1500:0:650,scale=470:-2',w=470,cx=540,cy=1490),
 dict(k='G3',a=at('sonra',ikiz[0])[0]+0.2,b=bnm[0]-0.4,img=SP+'/st/sr_124.5.png',card=1,crop='crop=1320:2200:0:330,scale=470:-2,crop=470:600:0:300',w=470,cx=540,cy=1490),
 dict(k='G7',a=at('benimkisi',ikiz[0])[0]-0.1,b=at('söylüyor',ikiz[0])[1]+0.4,src=100.8,full=1),
 dict(k='G3',a=bnm[0],b=bnm[0]+4.6,img=SP+'/st/sr_109.5.png',card=1,crop='crop=1320:2200:0:330,scale=470:-2,crop=470:600:0:80',w=470,cx=540,cy=1490),
 dict(k='G10m',a=matt[0]-0.2,b=at('çalışıyor')[1]+2.2,img=S+'/assets/matt_sticker.png',crop='scale=400:-2',w=400,cx=560,cy=1470),
]
SFX=[]
for g in G:
    if g.get('full'): SFX.append(['whoosh',g['a']-0.15])
    elif g['k']=='G10m': SFX.append(['pop',g['a']+0.44])
    else: SFX.append(['click',g['a']+0.44])
for w_ in ['düşünün','bakın']:
    try: SFX.append(['whoosh',at(w_)[0]-0.35])
    except Exception: pass
SFX.append(['pop',g8a+0.2])
try: SFX.append(['msg',at('benimkisi',at('cevap')[0])[0]-0.05])
except Exception: pass
json.dump(dict(SFX=SFX,G=G,g8=[g8a,g8b],g14=[g14a,g14b],TOT=TOT),open(SP+'/events.json','w'),indent=0)
print('TOT',TOT,'g8',g8a,'g14',g14a,'matt',matt[0])
for g in G: print(g['k'],round(g['a'],2),round(g['b'],2))
print('daktilo',t0,t1,'niye',EVENTS['niye'])
