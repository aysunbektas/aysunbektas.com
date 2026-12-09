import json, re
from PIL import ImageFont
A='/tmp/claude-0/s/797914534803/scratchpad/ai/'
P=json.load(open(A+'plan.json')); T=json.load(open(A+'timeline.json')); ST=T['starts']; DU=T['durs']
TOT=ST[-1]+DU[-1]
CH=json.load(open(A+'au/chunks.json'))
WALL=sorted([w for s in CH for w in s['words']])
TXT={c['id']:c['text'] for c in json.load(open(A+'chosen.json')) if 'text' in c}
TITLES=[c['title'] for c in json.load(open(A+'chosen.json')) if 'title' in c]

def mapt(i,t):
    p=P[i]; a=p['a']; h=0
    for s,e in p['holes']:
        if t>=e: h+=e-s
        elif t>s: t=e; h+=e-s
    return ST[i]+(t-a-h)/p['speed']

# ---- kelimeler: birleştirilmiş kurgunun kendi whisper dökümünden (birebir zamanlama)
QA=json.load(open(A+'au/kaba_qa.json'))
def uid_at(t):
    for i in range(len(P)):
        if ST[i]<=t<ST[i]+DU[i]-0.05: return P[i]['id']
    return P[-1]['id']
def low(x): return x.replace('I','ı').replace('İ','i').lower()
FIX={'gio':'geo','vazil':'vaseline','vazel':'vaseline','vazelin':'vaseline','vendis':"wendy's",'catherine':'kathryn','dov':'dove','der':'değer',
     'zekayı':'zekâyı','zeka':'zekâ','hikayeler':'hikâyeler','hikayelerini':'hikâyelerini','internete':'internette','müzik':'music',
     'yanmasanızda':'yan masanızda','yanmasanız':'yan masanız','çevremiçi':'çevrim içi','anlattı':'anlattığı','vazilin':"vaseline'in",'olumsuzlara':'olumsuzları','optimizasyonunun':'optimizasyonun'}
N=[]
for w in QA:
    t=low(w[2]); mid=(w[0]+w[1])/2
    if t.startswith("'") and N: N[-1][1]=w[1]; N[-1][2]+=t; continue
    if t.startswith('-') and N and re.fullmatch(r'\d+',N[-1][2]): N[-1][1]=w[1]; N[-1][2]+=t; continue
    N.append([w[0],w[1],t,uid_at(mid)])
for m in N:
    core=m[2].strip('.,?!…')
    if core in FIX: m[2]=m[2].replace(core,FIX[core])
    if m[2]=="%59'da": m[2]="%59'u da"
M=N
def at(word,after=0,uid=None):
    for m in M:
        if m[0]>=after-0.01 and word in m[2] and (uid is None or m[3]==uid): return m
    raise Exception(word)
def ustart(uid): i=[k for k,p in enumerate(P) if p['id']==uid][0]; return ST[i]
def uend(uid): i=[k for k,p in enumerate(P) if p['id']==uid][0]; return ST[i]+DU[i]-(0.6 if P[i].get('tag')=='end' else 0)
def uw(uid): return [m for m in M if m[3]==uid]

# ---- ASS yardımcıları
FD='/usr/share/fonts/opentype/inter/'
FONTS={"b":("Inter Display",-1,0,FD+"InterDisplay-Bold.otf",-0.035),"x":("Inter Display ExtraBold",0,0,FD+"InterDisplay-ExtraBold.otf",-0.045)}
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
        x=min(max(x,50),1030-total)
        for (t,word,st,sz,col),g in zip(words,gaps):
            word_ev(t,end,word,st,sz,col,round(x),round(y+sz*0.2)); x+=width(word,st,sz)+g
S_,M_,L_,XL=60,84,112,150
SUBY=1330
KEY=['yapay','ayrışacak','brandwatch','sekiz','prada','elle','emeğin','kathryn','tiktok','yan','dove','reddit','olumsuz','geo','haberler','uzman','vaseline','laboratuvar','ürünlere','minimalizm',"wendy's",'sarı','geçici','plak','apple','titreşim','slow','yorgunluğ','ilginç','sonuç','takip','benzemeye','şeffaf']
SMALL={'bir','de','da','ki','ve','bu','şu','ama','ya','mi','mı','değil','için','o','en','çok','ise','bile','gibi','göre','kadar','yani','daha','olan','dair','ilişkin','üzere'}

# ---- olaylar
EVT=dict()
u1=uw('1'); EVT['dak']=(u1[0][0],u1[-1][1]); EVT['dak_end']=ustart('2')+0.35
U3=uw('3'); g8a=U3[0][0]-0.05; g8b=uend('3')-0.05
U53=uw('53b'); cok=[m for m in U53 if m[2].startswith('çok')][0]; ilg=[m for m in U53 if 'ilginç' in m[2]][0]
deg=[m for m in U53 if m[2].startswith('değil')][0]; mi_=[m for m in U53 if m[2].startswith('mi')][0]
g14a=cok[0]-0.05; g14b=min(mi_[1]+0.6, ustart('54')-0.05)
NOSHOW=[(ustart('1'),EVT['dak_end']),(g8a,g8b),(g14a,g14b)]
def hidden(t): return any(a<=t<b for a,b in NOSHOW)
words=[m for m in M if not hidden(m[0])]
cl=[];cur=[]
for m in words:
    if cur and (m[0]-cur[-1][1]>0.35 or len(cur)>=4 or re.search(r'[.?!,…]$',cur[-1][2]) or m[3]!=cur[-1][3] and re.search(r'[.?!]$',cur[-1][2])): cl.append(cur); cur=[]
    cur.append(m)
if cur: cl.append(cur)
for k,c in enumerate(cl):
    nxt=cl[k+1][0][0] if k+1<len(cl) else c[-1][1]+0.6
    end=min(nxt, c[-1][1]+1.0)
    for a,b in NOSHOW:
        if c[-1][1]<a<end: end=a
    toks=[]; key_used=False
    for m in c:
        txt=m[2].strip(',.…')
        core=txt.strip('?!')
        k_=any(core.startswith(x) for x in KEY) and not key_used
        if k_: toks.append((m[0],txt,'x',XL if len(core)<=9 else L_,ORANGE)); key_used=True
        elif core in SMALL: toks.append((m[0],txt,'b',S_,WHITE))
        else: toks.append((m[0],txt,'b',M_,WHITE))
    lines=[]; i=0
    while i<len(toks):
        if toks[i][3]>=L_: lines.append(toks[i:i+1]); i+=1
        else:
            j=i+1
            if j<len(toks) and toks[j][3]<L_ and width(toks[i][1]+' '+toks[j][1],'b',M_)<900: j+=1
            lines.append(toks[i:j]); i=j
    offs=[-30,20,60,-10]
    cluster(SUBY,end,[(offs[n%4],l) for n,l in enumerate(lines)])

# ---- daktilo (ilk soru)
txt="peki bu markalar\nbirbirinden nasıl\nayrışacak?"
t0,t1=EVT['dak']; n=len(txt.replace('\n',''))
times=[t0+(t1-t0)*k/n for k in range(n)]
mono="\\an7\\fnInter Display\\b1\\fs96\\fsp-2\\1c&H002A5DE8&\\bord7\\3c&H000000&\\3a&H70&\\blur9\\shad0"
endT=EVT['dak_end']; vis=''; k=0
for ch in txt:
    if ch=='\n': vis+='\\N'; continue
    vis+=ch; a=times[k]; b=times[k+1] if k+1<n else t1; k+=1
    ev.append(f"Dialogue: 2,{ts(a)},{ts(b)},Base,,0,0,0,,{{\\pos(80,300){mono}}}{vis}{{\\alpha&HFF&}}_")
t=t1; on=True
while t<endT:
    b=min(endT,t+0.4)
    ev.append(f"Dialogue: 2,{ts(t)},{ts(b)},Base,,0,0,0,,{{\\pos(80,300){mono}}}{vis}{'' if on else '{\\alpha&HFF&}'}_"); on=not on; t=b

SH="\\bord0\\shad0\\blur0"
def shadowed(layer,a,b,pos,style,text,fade=(200,180),rise=14):
    x,y=pos
    ev.append(f"Dialogue: {layer},{ts(a)},{ts(b)},Base,,0,0,0,,{{\\an5\\move({x+4},{y+rise+6},{x+4},{y+6},0,220)\\fad{fade}{style}\\1c&H000000&\\1a&H58&\\blur10}}{text}")
    ev.append(f"Dialogue: {layer+1},{ts(a)},{ts(b)},Base,,0,0,0,,{{\\an5\\move({x},{y+rise},{x},{y},0,220)\\fad{fade}{style}}}{text}")
def wrap(text,size,maxw=900,st='b'):
    out=[];cur=''
    for w in text.split():
        c=(cur+' '+w).strip()
        if width(c,st,size)>maxw and cur: out.append(cur); cur=w
        else: cur=c
    out.append(cur); return out

# ---- G8: 106 milyon+
ev.append(f"Dialogue: 3,{ts(g8a+0.25)},{ts(g8b)},Base,,0,0,0,,{{\\an5\\pos(540,860)\\fnInter Display ExtraBold\\fs200\\fsp-8\\1c&H002A5DE8&\\fad(250,200)}}106 milyon+")
ev.append(f"Dialogue: 3,{ts(g8a+0.6)},{ts(g8b)},Base,,0,0,0,,{{\\an5\\pos(540,1010)\\fnInter Display\\b1\\fs76\\fsp-3\\1c&H00FFFFFF&\\fad(250,200)}}çevrim içi konuşma")
ev.append(f"Dialogue: 3,{ts(g8a+0.9)},{ts(g8b)},Base,,0,0,0,,{{\\an5\\pos(540,1100)\\fnInter Display\\b1\\fs46\\fsp-2\\1c&H00E6EFF5&\\fad(250,200)}}+ 1.000'den fazla pazarlamacı · Brandwatch 2027")

# ---- G14: çok / ilginç / değil mi?
SH14="\\bord0\\shad6\\4c&H000000&\\4a&H30&"
ev.append(f"Dialogue: 3,{ts(cok[0])},{ts(g14b)},Base,,0,0,0,,{{\\an5\\pos(540,800)\\fnInter Display ExtraBold\\fs170\\fsp-6\\1c&H00FFFFFF&{SH14}\\fad(120,200)}}çok")
ev.append(f"Dialogue: 3,{ts(ilg[0])},{ts(g14b)},Base,,0,0,0,,{{\\an5\\pos(540,990)\\fnInter Display ExtraBold\\fs250\\fsp-9\\1c&H002A5DE8&{SH14}\\fad(120,200)}}ilginç")
ev.append(f"Dialogue: 3,{ts(deg[0])},{ts(g14b)},Base,,0,0,0,,{{\\an5\\pos(540,1180)\\fnInter Display ExtraBold\\fs170\\fsp-6\\1c&H00FFFFFF&{SH14}\\fad(120,200)}}değil mi?")

# ---- Başlıklar (göğüs hizası, tek seferde, 0,2 sn fade + hafif yükselme)
SEC_FIRST={1:'5',2:'11',3:'14',4:'22',5:'31',6:'38',7:'43',8:'49'}
TT=[]
for n_,uid in SEC_FIRST.items():
    a=ustart(uid)+0.12; b=a+2.6
    num,title=TITLES[n_-1].split(' ',1)
    TT.append((n_,round(a,2),title))
    # üstte: turuncu yuvarlak içinde numara + yanında büyük başlık (2–3 satır), hepsi aynı anda
    FS=92; LH=96; TX=252
    L=wrap(title,FS,790,'x')
    if len(L)==1:
        ws=title.split(); h=len(ws)//2; L=[' '.join(ws[:h]),' '.join(ws[h:])]
    top=104; mid=top+LH*1.5
    R=108; k_=0.5523*R; CX=128
    circ=f"m {R} 0 b {R+k_:.1f} 0 {2*R} {R-k_:.1f} {2*R} {R} b {2*R} {R+k_:.1f} {R+k_:.1f} {2*R} {R} {2*R} b {R-k_:.1f} {2*R} 0 {R+k_:.1f} 0 {R} b 0 {R-k_:.1f} {R-k_:.1f} 0 {R} 0"
    POP="\\fscx112\\fscy112\\t(0,160,\\fscx100\\fscy100)\\fad(90,200)"
    ev.append(f"Dialogue: 6,{ts(a)},{ts(b)},Base,,0,0,0,,{{\\an5\\pos({CX+5},{mid+7:.0f})\\p1\\bord0\\shad0\\1c&H000000&\\1a&H60&\\blur12{POP}}}{circ}{{\\p0}}")
    ev.append(f"Dialogue: 7,{ts(a)},{ts(b)},Base,,0,0,0,,{{\\an5\\pos({CX},{mid:.0f})\\p1\\bord0\\shad0\\1c&H002A5DE8&{POP}}}{circ}{{\\p0}}")
    ev.append(f"Dialogue: 8,{ts(a)},{ts(b)},Base,,0,0,0,,{{\\an5\\pos({CX},{mid+4:.0f})\\fnInter Display ExtraBold\\b0\\fs138\\fsp-6\\1c&H00FFFFFF&\\bord0\\shad0{POP}}}{num}")
    for n2,l in enumerate(L):
        yy=top+LH*n2+LH/2
        ev.append(f"Dialogue: 6,{ts(a)},{ts(b)},Base,,0,0,0,,{{\\an4\\pos({TX+4},{yy+6:.0f})\\fnInter Display ExtraBold\\b0\\fs{FS}\\fsp-4\\1c&H000000&\\1a&H48&\\blur10\\bord0\\shad0{POP}}}{l}")
        ev.append(f"Dialogue: 7,{ts(a)},{ts(b)},Base,,0,0,0,,{{\\an4\\pos({TX},{yy:.0f})\\fnInter Display ExtraBold\\b0\\fs{FS}\\fsp-4\\1c&H00FFFFFF&\\bord0\\shad0{POP}}}{l}")

# ---- Veri yazıları (göğüs hizası)
DATA=[]
def data(a,b,num,cap,src):
    DATA.append([a,b,num,cap,src])
def data_emit(a,b,num,cap,src):
    shadowed(4,a,b,(540,990),"\\fnInter Display ExtraBold\\b0\\fs150\\fsp-7\\1c&H002A5DE8&",num)
    for j,l in enumerate(wrap(cap,52,900)):
        shadowed(4,a+0.12,b,(540,1102+j*60),"\\fnInter Display\\b1\\fs52\\fsp-2\\1c&H00FFFFFF&",l)
    source(a,b,src)
BW="Kaynak: Brandwatch, Digital Marketing Trends 2027"
u15=uw('15'); data(u15[0][0]-0.1,uend('15')+0.15,"%186","“Yapay zekâyla mı üretildi?” konuşmalarındaki artış",BW)
t59=ustart('22')+2.62; data(t59,uend('23')+0.1,"%59","pazarlamacı, yapay zekâ için optimizasyonun 2027'de şekilleneceğini düşünüyor",BW+" anketi")
t35=ustart('31')+2.62; data(t35,uend('32')+0.1,"3,5 milyon+","çevrim içi Vaseline kullanım önerisi","Kaynak: Unilever, 2026")
t150=ustart('38')+2.62; data(t150,uend('38')+0.35,"%150","minimalizme dair olumsuz konuşmalardaki artış",BW)
t19=ustart('43')+2.62; data(t19,uend('43')+0.05,"%19","geçici mağaza ziyaretini anlatan paylaşımlardaki artış",BW)
data(ustart('44a')+0.05,uend('44b')+0.1,"%32","plak, kaset gibi fiziksel medya konuşmalarındaki artış",BW)
data(ustart('50')+0.05,uend('50')+0.1,"%52","sosyal medya yorgunluğu konuşmalarındaki artış",BW)
data(ustart('51a')+0.05,uend('51c')+0.1,"%49","pazarlamacı, içerik üretimine ve stratejisine daha fazla zaman ayırıyor",BW+" anketi")

SRCY=1615
SRCS=[]
def source(a,b,text): SRCS.append([a,b,text])
def source_emit(a,b,text):
    ev.append(f"Dialogue: 5,{ts(a+0.15)},{ts(b)},Base,,0,0,0,,{{\\an5\\pos(540,{SRCY})\\fnInter Display\\b1\\fs32\\fsp-0.5\\1c&H00E6EFF5&\\bord0\\shad3\\4c&H000000&\\4a&H30&\\fad(200,180)}}{text}")
# ---- Kaynak etiketi (video kartları altında)
LAB=[]
def label(a,b,y,text): LAB.append([a,b,y,text])
def label_emit(a,b,y,text):
    ev.append(f"Dialogue: 5,{ts(a+0.5)},{ts(b)},Base,,0,0,0,,{{\\an5\\pos(540,{y})\\fnInter Display\\b1\\fs34\\fsp-1\\1c&H00E6EFF5&\\bord0\\shad3\\4c&H000000&\\4a&H40&\\fad(200,180)}}{text}")

# ---- Görsel olaylar
C=A+'cards/'
G=[]
CY=1100
def card(k,a,b,img,src,w=420,cy=CY,**kw): G.append(dict(k=k,a=a,b=b,img=img,w=w,cx=540,cy=cy,src=src,**kw))
def clip(k,a,b,vid,vss,src,w=300,cy=CY,ar=0.8):
    G.append(dict(k=k,a=a,b=b,vid=vid,vss=vss,w=w,cx=540,cy=cy,ar=ar,src=src))
U2=uw('2'); card('G3',U2[0][0]-0.45,uend('2')+0.05,C+'bw.png',"Kaynak: Brandwatch, Digital Marketing Trends 2027")
card('G3',ustart('6')+0.1-0.45,uend('6')+0.05,C+'bwblog.png',"Kaynak: Brandwatch blog · UCL & Exeter Üniversitesi araştırması (Science Advances, 2024)")
u7=uw('7'); elle=[m for m in u7 if m[2].startswith('elle')][0]
card('G3',u7[0][0]-0.45,elle[0]-0.05,C+'prada_lp.png',"Kaynak: Laughing Place · Prada Holiday 2026 kampanyası")
sl_b=uend('8')+0.15
G.append(dict(k='G4',a=elle[0]-0.45,b=sl_b,imgs=[C+'prada_sk1.png',C+'prada_sk2.png',C+'prada_fin.png'],w=300,cx=540,cy=CY,src="Görseller: Prada, “Drawing Prada” Holiday 2026 kampanyası"))
u11=uw('11'); kt=[m for m in u11 if 'kathryn' in m[2]][0]
st_a=max(kt[0]-0.3, TT[1][1]+2.45); st_b=ustart('12')+1.6
G.append(dict(k='G10',a=st_a,b=st_b,img=A+'st/kt_vogue.png',w=420,cx=560,cy=CY,sticker=1,src="Fotoğraf: British Vogue"))
u12=uw('12'); t300=[m for m in u12 if m[2].startswith('300')][0]
clip('G3v',st_b+0.05,t300[0]-0.5,A+'web/vid/kt_tiktok.mp4',1.0,"Kaynak: @kathrynlturner · TikTok")
card('G3',t300[0]-0.45,uend('12')+0.2,C+'kt_tiktok.png',"Kaynak: TikTok @kathrynlturner (Kasım 2026)")
card('G3',ustart('17b')-0.45+0.1,uend('17b')+0.05,C+'dove_mdive.png',"Kaynak: Marketing Dive · Dove “r/eal reviews”")
card('G3',ustart('18')-0.45+0.1,uend('18')+0.25,C+'dove_bb.png',"Görsel: Dove / Ogilvy, “r/eal reviews” kampanyası")
card('G3',ustart('33')-0.45+0.1,uend('33')+0.1,C+'vaseline.png',"Kaynak: Unilever, 2026")
u39=uw('39'); clip('G3v',u39[0][0]+0.3,uend('40')+0.1,A+'web/vid/wendys_ig.mp4',7.2,"Kaynak: Wendy's · Instagram")
u45=uw('45'); clip('G3v',u45[0][0]-0.45,uend('46')+0.15,A+'web/vid/apple_ig.mp4',0.2,"Kaynak: Apple Music · Instagram")

# sıralı yerleşim: her öğe bir sonrakinden 0,08 sn önce kalkar
items=[(g8a,'X',None),(g14a,'X',None)]+[(a,'T',None) for n,a,_ in TT]+[(d[0],'D',d) for d in DATA]+[((g['a']+0.45 if g['k']!='G10' else g['a']),'G',g) for g in G]
items.sort(key=lambda x:x[0])
for (s0,kind,o),(s1,_,_) in zip(items,items[1:]):
    if kind=='D': o[1]=min(o[1],s1-0.08)
    if kind=='G':
        nb=min(o['b'],s1-0.08)
        for l in LAB:
            if abs(l[1]-o['b'])<0.01: l[1]=nb
        o['b']=nb
for d in DATA: data_emit(*d)
for l in LAB: label_emit(*l)
for g in G: source(g['a']+(0.45 if g['k']!='G10' else 0),g['b'],g['src'])
source(g8a,g8b,"Kaynak: Brandwatch, Digital Marketing Trends 2027")
for x in SRCS: source_emit(*x)
SFX=[]
for g in G:
    if g['k']=='G10': SFX.append(['pop',g['a']+0.44])
    else: SFX.append(['click',g['a']+0.44])
SFX.append(['pop',g8a+0.2])
for a,b,num,_,_ in DATA: SFX.append(['pop',a+0.02])
SFX.append(['whoosh',at('bakın',uid='17a')[0]-0.3])
SFX.append(['whoosh',at('bir',uid='19')[0]-0.3])
SFX.append(['whoosh',at('benim',uid='54')[0]-0.3])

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
open(A+'final.ass','w').write(hdr+"\n".join(ev)+"\n")
# çakışma kontrolü (göğüs bölgesi: başlık, veri, kart)
spans=[(a,a+2.4,'T'+str(n)) for n,a,_ in TT]+[(d[0],d[1],d[2]) for d in DATA]+[(g['a']+0.45,g['b'],g['k']+':'+(g.get('img') or g.get('vid') or 'slide').split('/')[-1]) for g in G]
spans.sort()
for x,y in zip(spans,spans[1:]):
    if y[0]<x[1]-0.05: print('ÇAKIŞMA',x,y)
json.dump(dict(SFX=SFX,G=G,g8=[g8a,g8b],g14=[g14a,g14b],TOT=TOT,TT=TT,dak=[EVT['dak'][0],EVT['dak'][1]]),open(A+'events.json','w'),indent=0)
print('TOT',round(TOT,2))
for n,a,t in TT: print('başlık',n,a,t)
print('daktilo',round(EVT['dak'][0],2),round(EVT['dak'][1],2))
