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
FIX={'gio':'geo','vazil':'vaseline','vazel':'vaseline','vazelin':'vaseline','vendis':"wendy's",'catherine':'kathryn','dov':'dove','dovna':'dove ne','ulaştık':'başlık','marksall':'marks &','pazarlamacılığın':'pazarlamacıların','yaptığımızda':'yaptığımız da','der':'değer',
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
def uend(uid): i=[k for k,p in enumerate(P) if p['id']==uid][0]; return ST[i]+DU[i]-(2.4 if P[i].get('tag')=='end' else 0)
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

# ---- G14: çok / ilginç / değil mi?
SH14="\\bord0\\shad6\\4c&H000000&\\4a&H30&"
ev.append(f"Dialogue: 3,{ts(cok[0])},{ts(g14b)},Base,,0,0,0,,{{\\an5\\pos(540,800)\\fnInter Display ExtraBold\\fs170\\fsp-6\\1c&H00FFFFFF&{SH14}\\fad(120,200)}}çok")
ev.append(f"Dialogue: 3,{ts(ilg[0])},{ts(g14b)},Base,,0,0,0,,{{\\an5\\pos(540,990)\\fnInter Display ExtraBold\\fs250\\fsp-9\\1c&H002A5DE8&{SH14}\\fad(120,200)}}ilginç")
ev.append(f"Dialogue: 3,{ts(deg[0])},{ts(g14b)},Base,,0,0,0,,{{\\an5\\pos(540,1180)\\fnInter Display ExtraBold\\fs170\\fsp-6\\1c&H00FFFFFF&{SH14}\\fad(120,200)}}değil mi?")

# ---- Başlıklar (göğüs hizası, tek seferde, 0,2 sn fade + hafif yükselme)
SEC_FIRST={1:'5',2:'11r',3:'14r',4:'22p',5:'31',6:'38',7:'43',8:'49r'}
TT=[]
for n_,uid in SEC_FIRST.items():
    a=ustart(uid)+0.12; b=a+2.6
    num,title=TITLES[n_-1].split(' ',1); num=num.lstrip('0') or '0'
    TT.append((n_,round(a,2),title))
    # üstte: dev turuncu numara + yanında sık satırlı büyük başlık, hepsi aynı anda
    FS=96; LH=82
    NW=width(num,'x',340)+30
    TX=int(30+NW+28); L=wrap(title,FS,1080-TX-26,'x')
    top=100; mid=top+LH*max(3,len(L))/2
    POP="\\fscx112\\fscy112\\t(0,160,\\fscx100\\fscy100)\\fad(90,200)"
    NB="\\fnInter Display ExtraBold\\b0\\fs340\\fsp-10\\shad0"
    ev.append(f"Dialogue: 6,{ts(a)},{ts(b)},Base,,0,0,0,,{{\\an4\\pos({30+6},{mid+10:.0f}){NB}\\bord0\\1c&H000000&\\1a&H38&\\blur18{POP}}}{num}")
    ev.append(f"Dialogue: 7,{ts(a)},{ts(b)},Base,,0,0,0,,{{\\an4\\pos(30,{mid:.0f}){NB}\\bord5\\3c&H00FFFFFF&\\1c&H002A5DE8&{POP}}}{num}")
    for n2,l in enumerate(L):
        yy=top+LH*n2+LH/2
        ev.append(f"Dialogue: 6,{ts(a)},{ts(b)},Base,,0,0,0,,{{\\an4\\pos({TX+4},{yy+6:.0f})\\fnInter Display ExtraBold\\b0\\fs{FS}\\fsp-4\\1c&H000000&\\1a&H48&\\blur10\\bord0\\shad0{POP}}}{l}")
        ev.append(f"Dialogue: 7,{ts(a)},{ts(b)},Base,,0,0,0,,{{\\an4\\pos({TX},{yy:.0f})\\fnInter Display ExtraBold\\b0\\fs{FS}\\fsp-4\\1c&H00FFFFFF&\\bord0\\shad0{POP}}}{l}")

# ---- Veri bantları: turuncu şerit (göbek hizası) + üstünde küçük grafik; bu sürede altyazı gizlenir
BY=1370; BH=270; BTOP=BY-BH//2
BANDS=[]
def band(a,b,src,num=None,cap=None,rows=None,chart=None,end=False):
    BANDS.append(dict(a=a,b=b,src=src,num=num,cap=cap,rows=rows,chart=chart,end=end))
def rect(w,h): return f"m 0 0 l {w} 0 {w} {h} 0 {h}"
def circ(d):
    r=d/2; k=0.5523*r
    return f"m {r} 0 b {r+k:.1f} 0 {d} {r-k:.1f} {d} {r} b {d} {r+k:.1f} {r+k:.1f} {d} {r} {d} b {r-k:.1f} {d} 0 {r+k:.1f} 0 {r} b 0 {r-k:.1f} {r-k:.1f} 0 {r} 0"
NUMF="\\fnInter Display ExtraBold\\b0\\fsp-6\\bord0\\shad0"
CAPF="\\fnInter Display\\b1\\fsp-1.5\\bord0\\shad0"
def appear(ms,pop=True):
    s=f"\\alpha&HFF&\\t({ms},{ms+1},\\alpha&H00&)"
    if pop: s+=f"\\fscx114\\fscy114\\t({ms},{ms+160},\\fscx100\\fscy100)"
    return s
def band_emit(d):
    a,b=d['a'],d['b']; FO="\\fad(0,200)"
    # gölge + şerit (soldan sağa açılır)
    ev.append(f"Dialogue: 3,{ts(a)},{ts(b)},Base,,0,0,0,,{{\\an7\\pos(0,{BTOP+12})\\p1\\bord0\\shad0\\1c&H000000&\\1a&H70&\\blur18\\fscx0\\t(0,220,\\fscx100){FO}}}{rect(1080,BH)}{{\\p0}}")
    ev.append(f"Dialogue: 4,{ts(a)},{ts(b)},Base,,0,0,0,,{{\\an7\\pos(0,{BTOP})\\p1\\bord0\\shad0\\1c{ORANGE}\\fscx0\\t(0,220,\\fscx100){FO}}}{rect(1080,BH)}{{\\p0}}")
    if d['end']:
        L=d['cap']
        for j,l in enumerate(L):
            y=BY+(j-(len(L)-1)/2)*80
            ev.append(f"Dialogue: 5,{ts(a)},{ts(b)},Base,,0,0,0,,{{\\an5\\pos(540,{y:.0f}){NUMF}\\fs74\\1c&H00FFFFFF&{appear(200+j*260)}{FO}}}{l}")
        return
    if d['rows']:
        for j,(t,num,cap) in enumerate(d['rows']):
            y=BY+(j-0.5)*116; ms=max(200,int((t-a)*1000))
            nw=width(num,'x',104)
            ev.append(f"Dialogue: 5,{ts(a)},{ts(b)},Base,,0,0,0,,{{\\an4\\pos(56,{y:.0f}){NUMF}\\fs104\\1c&H00FFFFFF&{appear(ms)}{FO}}}{num}")
            ev.append(f"Dialogue: 5,{ts(a)},{ts(b)},Base,,0,0,0,,{{\\an4\\pos({56+nw+34:.0f},{y+4:.0f}){CAPF}\\fs52\\1c&H00FFFFFF&{appear(ms+120,False)}{FO}}}{cap}")
    else:
        NF=150 if len(d['num'])<=4 else 112
        nw=width(d['num'],'x',NF)
        ev.append(f"Dialogue: 5,{ts(a)},{ts(b)},Base,,0,0,0,,{{\\an4\\pos(56,{BY+4}){NUMF}\\fs{NF}\\1c&H00FFFFFF&{appear(200)}{FO}}}{d['num']}")
        cx=56+nw+40; L=wrap(d['cap'],58,1080-cx-40)
        for j,l in enumerate(L):
            y=BY+(j-(len(L)-1)/2)*64
            ev.append(f"Dialogue: 5,{ts(a)},{ts(b)},Base,,0,0,0,,{{\\an4\\pos({cx:.0f},{y:.0f}){CAPF}\\fs58\\1c&H00FFFFFF&{appear(330,False)}{FO}}}{l}")
    c=d['chart']
    if not c: return
    base=BTOP-26
    LBL="\\fnInter Display\\b1\\fs42\\fsp-1\\1c&H00FFFFFF&\\bord0\\shad3\\4c&H000000&\\4a&H40&"
    if c[0]=='bars':           # ('bars', oran)  geçen yıl → bu yıl
        r=c[1]; H=190; h1=H/r; W=118; G=56; x1=540-W-G/2; x2=540+G/2
        for x,h,col,lab,dl in [(x1,h1,"\\1c&H00FFFFFF&\\1a&H50&","geçen yıl",250),(x2,H,f"\\1c{ORANGE}\\bord4\\3c&H00FFFFFF&","bu yıl",420)]:
            ev.append(f"Dialogue: 4,{ts(a)},{ts(b)},Base,,0,0,0,,{{\\an1\\pos({x:.0f},{base})\\p1\\shad0\\bord0{col}\\fscy0\\t({dl},{dl+380},\\fscy100){FO}}}{rect(W,round(h))}{{\\p0}}")
            ev.append(f"Dialogue: 5,{ts(a)},{ts(b)},Base,,0,0,0,,{{\\an2\\pos({x+W/2:.0f},{base-h-14:.0f}){LBL}{appear(dl+380,False)}{FO}}}{lab}")
    if c[0]=='dots':           # ('dots', dolu, etiket)
        n,lab=c[1],c[2]; D=58; SP=78; x0=540-(10*SP-(SP-D))/2; y=base-D
        for k in range(10):
            col=f"\\1c{ORANGE}\\bord4\\3c&H00FFFFFF&" if k<n else "\\1c&H00FFFFFF&\\1a&H60&\\bord0"
            dl=250+k*55
            ev.append(f"Dialogue: 4,{ts(a)},{ts(b)},Base,,0,0,0,,{{\\an7\\pos({x0+k*SP:.0f},{y})\\p1\\shad0{col}{appear(dl)}{FO}}}{circ(D)}{{\\p0}}")
        ev.append(f"Dialogue: 5,{ts(a)},{ts(b)},Base,,0,0,0,,{{\\an2\\pos(540,{y-16}){LBL}\\fs46{appear(250,False)}{FO}}}{lab}")

BW="Kaynak: Brandwatch, Digital Marketing Trends 2027"
band(g8a+0.1,g8b,BW,num="106 milyon+",cap="çevrim içi konuşma incelendi")
u15=uw('15'); band(u15[0][0]-0.1,uend('15')+0.15,BW,num="%186",cap="“Bunu yapay zekâ mı üretti?” tartışması",chart=('bars',2.86))
band(ustart('22q')+0.02,uend('23')+0.1,BW+" anketi",num="%59",cap="pazarlamacıya göre yapay zekâ optimizasyonu 2027'de şekillenecek",chart=('dots',6,"her 10 pazarlamacıdan 6'sı"))
mil=[m for m in uw('31') if m[2].startswith('milyon')][0]
band(mil[0]-0.1,uend('32')+0.1,"Kaynak: Unilever, 2026",num="3,5 milyon+",cap="paylaşılan Vaseline kullanım önerisi")
band(ustart('38')+0.05,uend('38')+0.3,BW,num="%150",cap="minimalizme yönelik olumsuz konuşmalar",chart=('bars',2.5))
p19=[m for m in uw('43') if '19' in m[2]][0]; p32=[m for m in uw('44b') if '32' in m[2]][0]
band(p19[0]-0.15,uend('44b')+0.1,BW,rows=[(p19[0]-0.15,"+%19","pop-up mağaza paylaşımları"),(p32[0]-0.05,"+%32","plak ve kaset konuşmaları")])
band(ustart('50r')+0.05,uend('50r')+0.1,BW,num="%52",cap="sosyal medya yorgunluğu konuşmaları",chart=('bars',1.52))
band(ustart('51a')+0.05,uend('51cr')+0.1,BW+" anketi",num="%49",cap="pazarlamacı içeriğe daha çok zaman ayırıyor",chart=('dots',5,"neredeyse her 2 pazarlamacıdan 1'i"))
END_A=uend('55r')+0.1
band(END_A,TOT,None,cap=["Yapay zekâ herkeste var.","Fark, taklit edilemeyende."],end=True)

def subtitles():
    NOSHOW=[(ustart('1'),EVT['dak_end']),(g14a,g14b)]+[(d['a'],d['b']) for d in BANDS]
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


SRCY=1872
SRCS=[]
def source(a,b,text): SRCS.append([a,b,text])
def source_emit(a,b,text):
    ev.append(f"Dialogue: 5,{ts(a+0.15)},{ts(b)},Base,,0,0,0,,{{\\an5\\pos(540,{SRCY})\\fnInter Display ExtraLight\\b0\\fs38\\fsp0\\1c&H00FFFFFF&\\bord0\\shad2\\4c&H000000&\\4a&H40&\\fad(200,180)}}{text}")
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
u11=uw('11r'); kt=[m for m in u11 if 'kathryn' in m[2]][0]
st_a=kt[0]-0.3; st_b=ustart('12r')+0.05
G.append(dict(k='G10',a=st_a,b=st_b,img=A+'st/kt_vogue.png',w=420,cx=560,cy=CY,sticker=1,src="Fotoğraf: British Vogue"))
u12=uw('12r'); t300=[m for m in u12 if m[2].startswith('300')][0]
clip('G3v',st_b+0.05,t300[0]-0.5,A+'web/vid/kt_tiktok.mp4',1.0,"Kaynak: @kathrynlturner · TikTok")
card('G3',t300[0]-0.45,uend('12r')+0.2,C+'kt_tiktok.png',"Kaynak: TikTok @kathrynlturner (Kasım 2026)")
card('G3',ustart('17b')-0.45+0.1,uend('17b')+0.05,C+'dove_mdive.png',"Kaynak: Marketing Dive · Dove “r/eal reviews”")
card('G3',ustart('18')-0.45+0.1,uend('18')+0.25,C+'dove_bb.png',"Görsel: Dove / Ogilvy, “r/eal reviews” kampanyası")
card('G3',ustart('33')-0.45+0.1,uend('33')+0.1,C+'vaseline.png',"Kaynak: Unilever, 2026")
u39=uw('39'); clip('G3v',u39[0][0]+0.3,uend('40r')+0.1,A+'web/vid/wendys_ig.mp4',7.2,"Kaynak: Wendy's · Instagram")
u45=uw('45r'); clip('G3v',u45[0][0]-0.45,uend('46')+0.15,A+'web/vid/apple_ig.mp4',0.2,"Kaynak: Apple Music · Instagram")

# sıralı yerleşim: her öğe bir sonrakinden 0,08 sn önce kalkar
items=[(g14a,'X',None)]+[(d['a'],'D',d) for d in BANDS]+[((g['a']+0.45 if g['k']!='G10' else g['a']),'G',g) for g in G]
items.sort(key=lambda x:x[0])
for (s0,kind,o),(s1,_,_) in zip(items,items[1:]):
    if kind=='D': o['b']=min(o['b'],s1-0.08)
    if kind=='G':
        nb=min(o['b'],s1-0.08)
        for l in LAB:
            if abs(l[1]-o['b'])<0.01: l[1]=nb
        o['b']=nb
for d in BANDS:
    band_emit(d)
    if d['src']: source(d['a'],d['b'],d['src'])
subtitles()
# kapanış çağrısı
ev.append(f"Dialogue: 5,{ts(END_A+1.0)},{ts(TOT)},Base,,0,0,0,,{{\\an5\\pos(540,{BY+BH//2+70})\\fnInter Display\\b1\\fs54\\fsp-1.5\\1c&H00FFFFFF&\\bord6\\3c&H000000&\\3a&H70&\\blur8\\shad0\\fad(250,0)}}Sizin markanızı ne ayrıştırıyor? Yorumlara yazın.")
for l in LAB: label_emit(*l)
for g in G: source(g['a']+(0.45 if g['k']!='G10' else 0),g['b'],g['src'])
for x in SRCS: source_emit(*x)
SFX=[]  # Aysun tüm efektleri CapCut'ta kendisi ekler; render'a SFX gömülmez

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
spans=[(a,a+2.4,'T'+str(n)) for n,a,_ in TT]+[(d['a'],d['b'],d['num'] or 'end') for d in BANDS]+[(g['a']+0.45,g['b'],g['k']+':'+(g.get('img') or g.get('vid') or 'slide').split('/')[-1]) for g in G]
spans.sort()
for x,y in zip(spans,spans[1:]):
    if y[0]<x[1]-0.05: print('ÇAKIŞMA',x,y)
json.dump(dict(SFX=SFX,G=G,g14=[g14a,g14b],TOT=TOT,TT=TT,dak=[EVT['dak'][0],EVT['dak'][1]]),open(A+'events.json','w'),indent=0)
print('TOT',round(TOT,2))
for n,a,t in TT: print('başlık',n,a,t)
print('daktilo',round(EVT['dak'][0],2),round(EVT['dak'][1],2))
