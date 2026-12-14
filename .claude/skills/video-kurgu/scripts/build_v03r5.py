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
FIX={'vazil':'vaselin','vazel':'vaselin','vazelin':'vaselin','vaseline':'vaselin','takip':'taklit','gio':'geo','vendis':"wendy's",'catherine':'kathryn','dov':'dove','dovna':'dove ne','ulaştık':'başlık','marksall':'marks &','pazarlamacılığın':'pazarlamacıların','yaptığımızda':'yaptığımız da','der':'değer',
     'zekayı':'zekâyı','zeka':'zekâ','hikayeler':'hikâyeler','hikayelerini':'hikâyelerini','internete':'internette','müzik':'music',
     'yanmasanızda':'yan masanızda','yanmasanız':'yan masanız','çevremiçi':'çevrim içi','anlattı':'anlattığı','vazilin':"vaselin'in",'ulaştık':'başlık','olumsuzlara':'olumsuzları','deneyimleri':'deneyimlere','ilgili':'ilgi de','optimizasyonunun':'optimizasyonun'}
N=[]
for w in QA:
    t=low(w[2]); mid=(w[0]+w[1])/2
    if t.startswith("'") and N: N[-1][1]=w[1]; N[-1][2]+=t; continue
    if t.startswith('-') and N and re.fullmatch(r'\d+',N[-1][2]): N[-1][1]=w[1]; N[-1][2]+=t; continue
    N.append([w[0],w[1],t,uid_at(mid)])
for m in N:
    core=m[2].strip('.,?!…')
    base=core.split("'")[0]
    if core in FIX: m[2]=m[2].replace(core,FIX[core])
    elif base in FIX: m[2]=m[2].replace(base,FIX[base],1)
    if m[2]=="%59'da": m[2]="%59'u da"
M=N
def at(word,after=0,uid=None):
    for m in M:
        if m[0]>=after-0.01 and word in m[2] and (uid is None or m[3]==uid): return m
    raise Exception(word)
def ustart(uid): i=[k for k,p in enumerate(P) if p['id']==uid][0]; return ST[i]
def uend(uid): i=[k for k,p in enumerate(P) if p['id']==uid][0]; return ST[i]+DU[i]-(0.35 if P[i].get('tag')=='end' else 0)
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
    ev.append(f"Dialogue: 1,{ts(a)},{ts(b)},Base,,0,0,0,,{{{base}\\move({x+5},{y+rise+6},{x+5},{y+6},0,{fin+40})\\fad({fin},{fout})\\1c&H000000&\\1a&H50&\\blur9}}{word}")
    ev.append(f"Dialogue: 2,{ts(a)},{ts(b)},Base,,0,0,0,,{{{base}\\move({x},{y+rise},{x},{y},0,{fin+40})\\fad({fin},{fout})\\1c{color}}}{word}")
def cluster(top,end,lines,cx=None):
    # Aysun: dolgu yalnızca yazının kendisinde (satır başına sıkı, yuvarlak koyu şerit), kare alan YOK; göbek hizasında
    cx=cx or SCX; PX=22
    hs=[max(w[3] for w in ws) for _,ws in lines]
    tots=[]
    for off,words in lines:
        gaps=[width(" ",w[2],w[3])*1.5 for w in words]
        tots.append(sum(width(w[1],w[2],w[3]) for w in words)+sum(gaps[:-1]))
    hh=sum(h*0.80 for h in hs)+0.25*hs[-1]
    # göbek hizası (Aysun: göbeğim şiş): blok altı = çene + 650, en fazla 1588 (altyazıya özel alt sınır; şablon 1651, Aysun'un ekranında kullanıcı adı ≈1610)
    a_=min(w[0] for _,ws in lines for w in ws)
    # Video 03 ÖZEL (Aysun: 'bu video özelinde güvenli alanı aşabiliriz'): göbek defterin sağında, çene+730 civarı, x≈600
    cx=600; y=min(chin(a_)+730-hh/2,1850-hh)
    for (off,words),total,size in zip(lines,tots,hs):
        y+=size*0.80
        gaps=[width(" ",w[2],w[3])*1.5 for w in words]
        x=min(max(cx-total/2,SL),1000-total)
        # şerit: harflerin gerçek yüksekliği kadar (x-yüksekliği+üst/alt pay)
        sx0=int(x-PX); sy0=int(y+size*0.2-size*0.78); sw=int(total+2*PX); sh=int(size*0.98)
        a0=words[0][0]-0.04
        # şerit kelimeyle birlikte uzar: yalnızca görünen yazının arkası dolu (\clip animasyonu)
        xe=[];xx=x
        for (t,word,st,sz,col),g in zip(words,gaps): xx+=width(word,st,sz); xe.append((t,int(xx+PX))); xx+=g
        c0,c1=sy0-2,sy0+sh+2
        clip=f"\\clip({sx0-2},{c0},{xe[0][1]},{c1})"+"".join(f"\\t({int((t-a0)*1000)},{int((t-a0)*1000)+90},\\clip({sx0-2},{c0},{e},{c1}))" for t,e in xe[1:])
        ev.append(f"Dialogue: 0,{ts(a0)},{ts(end)},Base,,0,0,0,,{{\\an7\\pos({sx0},{sy0})\\p1\\bord0\\shad0\\1c&H00141010&\\1a&H40&{clip}\\fad(80,90)}}"+rr(sw,sh,min(18,sh//3))+"{\\p0}")
        for (t,word,st,sz,col),g in zip(words,gaps):
            word_ev(t,end,word,st,sz,col,round(x),round(y+sz*0.2)); x+=width(word,st,sz)+g
YELLOW='&H0000C8FF'   # 'sarı' kelimesi sarı yazılır (Aysun)
S_,M_,L_,XL=68,94,122,164
SUBY=1330
KEY=['yapay','ayrışacak','brandwatch','sekiz','prada','elle','emeğin','kathryn','tiktok','yan','dove','reddit','olumsuz','geo','haberler','uzman','vaselin','laboratuvar','ürünlere','minimalizm',"wendy's",'sarı','geçici','plak','apple','titreşim','slow','yorgunluğ','ilginç','sonuç','takip','benzemeye','şeffaf']
SMALL={'bir','de','da','ki','ve','bu','şu','ama','ya','mi','mı','değil','için','o','en','çok','ise','bile','gibi','göre','kadar','yani','daha','olan','dair','ilişkin','üzere'}


def wrap(text,size,maxw=900,st='b'):
    out=[];cur=''
    for w in text.split():
        c=(cur+' '+w).strip()
        if width(c,st,size)>maxw and cur: out.append(cur); cur=w
        else: cur=c
    out.append(cur); return out
# ---- marka adları büyük harfle
BRANDS={'brandwatch':'Brandwatch','prada':'Prada','marks':'Marks','spencer':'Spencer','kathryn':'Kathryn','turner':'Turner','tiktok':'TikTok','dove':'Dove','reddit':'Reddit','geo':'GEO','seo':'SEO','vaselin':'Vaselin',"wendy":"Wendy",'apple':'Apple','music':'Music','gpt':'GPT'}
def caps(w):
    for k,v in BRANDS.items():
        if w.startswith(k) and (len(w)==len(k) or not w[len(k)].isalpha()): return v+w[len(k):]
    return w
FP=json.load(open(A+'facepos.json'))
def pid_at(t):
    for i in range(len(P)):
        if ST[i]<=t<ST[i]+DU[i]: return P[i]['id']
    return P[-1]['id']
# GÜVENLİ ALAN (KURGU_KILAVUZU §6): x 114–964 (y>=850'de x<=880), y 270–1520
SL,SR,SRL,ST_,SB,SYL=114,964,880,270,1520,850
SCX=(SL+SRL)//2
def chin(t): return FP.get(pid_at(t),[1000])[0]
def subtop(t): return int(min(max(chin(t)+470,1420),1540))

EVT=dict()
ev_sfx=[]
SHD="\\bord0\\shad0\\1c&H000000&\\1a&H45&\\blur14"
# ---- Soru: sağ üstte, sıkı satırlı, satır satır efektle gelen büyük yazı
import sys; sys.path.insert(0,A+'code'); from rz import layout, ink
def RZ_EMIT(items,a_end,big_key_pop=True):
    for txt,fs,x,y,t,key in items:
        st=f"\\an7\\fnInter Display ExtraBold\\b0\\fs{fs}\\fsp{-0.045*fs:.1f}"
        IN=f"\\alpha&HFF&\\t(0,110,\\alpha&H00&)\\blur8\\t(0,200,\\blur0)"
        pop="\\fscx110\\fscy110\\t(0,170,\\fscx100\\fscy100)" if key else ""
        mv=f"\\move({x},{y+46},{x},{y},0,200)"
        ev.append(f"Dialogue: 6,{ts(t)},{ts(a_end)},Base,,0,0,0,,{{{mv.replace(f'({x},{y+46},{x},{y}',f'({x+4},{y+53},{x+4},{y+7}')}{st}\\bord0\\shad0\\1c&H000000&\\1a&H40&\\blur12\\alpha&HFF&\\t(0,110,\\alpha&H40&){pop}\\fad(0,160)}}{txt}")
        col=f"\\1c{ORANGE}\\bord4\\3c&H00FFFFFF&" if key else "\\1c&H00FFFFFF&\\bord0"
        ev.append(f"Dialogue: 7,{ts(t)},{ts(a_end)},Base,,0,0,0,,{{{mv}{st}{col}\\shad0{IN}{pop}\\fad(0,160)}}{txt}")
def zone(t0,t1,title_on=False,pid=None):
    pid=pid or pid_at((t0+t1)/2); f=FP.get(pid,[1000,900,200,600,350])
    x0=max(f[3]+40,560); W=SR-22-x0   # pop %110 + gölge payı
    top=ST_+24
    bot=min(f[0]+60,SYL-50)   # satır aşağıdan kayarak gelir: 850 sınırını geçmesin
    return x0,W,top,bot
u1=uw('1'); Q_END=ustart('2')+0.15
qw=[m[0]-0.03 for m in u1]
QL=[("peki bu",qw[0],0),("markalar",qw[2],0),("birbirinden",qw[3],0),("nasıl",qw[4],0),("ayrışacak?",qw[5],1)]
x0,W,top,bot=zone(u1[0][0],Q_END,pid='1')
items,hgt=layout(QL,x0,W,top,EM,hi=170)
RZ_EMIT(items,Q_END)
ev_sfx.append(('whoosh',u1[0][0]-0.12))  # 'ayrışacak?'ta çan YOK (Aysun)
EVT['q']=(u1[0][0]-0.05,Q_END)
# ---- G14: çok / ilginç / değil mi? (göbek hizası)
U53=uw('53b'); cok=[m for m in U53 if m[2].startswith('çok')][0]; ilg=[m for m in U53 if 'ilginç' in m[2]][0]
deg=[m for m in U53 if m[2].startswith('değil')][0]
g14a=cok[0]-0.05; g14b=min(U53[-1][1]+0.6, ustart('54')-0.05)
c53=FP['53b'][0]
SH14="\\bord0\\shad6\\4c&H000000&\\4a&H30&"
_d=min(c53+570,1500); _i=min(c53+380,_d-160); _c=min(c53+190,_i-160)   # yığın alttan, çakışmasız (güvenli alan)
for t_,yy,fs,col,txt_ in [(cok[0],_c,150,WHITE,'çok'),(ilg[0],_i,240,ORANGE,'ilginç'),(deg[0],_d,150,WHITE,'değil mi?')]:
    ev.append(f"Dialogue: 3,{ts(t_)},{ts(g14b)},Base,,0,0,0,,{{\\an5\\pos({SCX},{yy:.0f})\\fnInter Display ExtraBold\\fs{fs}\\fsp-6\\1c{col}{SH14}\\fscx125\\fscy125\\t(0,140,\\fscx100\\fscy100)\\fad(60,200)}}{txt_}")

# ---- Başlıklar: numara yukarıdan düşer, satırlar aşağıdan kayar, tık sesiyle "beliriverir"
SEC_FIRST={1:'5',2:'10a',3:'14r',4:'21',5:'29',6:'36',7:'42a',8:'48'}
TT=[]
for n_,uid in SEC_FIRST.items():
    a=ustart(uid)+0.10; b=a+2.6
    num,title=TITLES[n_-1].split(' ',1); num=num.lstrip('0') or '0'
    TT.append((n_,round(a,2),title))
    FS=88; LH=76
    NW=width(num,'x',340)+30
    TX=int(SL+NW+28); L=wrap(title,FS,SRL-TX-10,'x')
    # yüze yazı gelmez (Aysun): başlık çenenin altında, göbek hizasında; güvenli alan içinde
    blockh=max(280,LH*len(L)); top=int(min(chin(a+0.3)+130,SB-60-blockh)); mid=top+blockh/2
    NB="\\fnInter Display ExtraBold\\b0\\fs340\\fsp-10\\shad0"
    OUT=f"\\t({int((b-a)*1000)-170},{int((b-a)*1000)},\\alpha&HFF&)"
    D=170
    ev.append(f"Dialogue: 6,{ts(a)},{ts(b)},Base,,0,0,0,,{{\\an4\\move({SL+6},{mid+10-60:.0f},{SL+6},{mid+10:.0f},0,{D}){NB}\\bord0\\1c&H000000&\\1a&H38&\\blur18\\alpha&HFF&\\t(0,90,\\alpha&H38&){OUT}}}{num}")
    ev.append(f"Dialogue: 7,{ts(a)},{ts(b)},Base,,0,0,0,,{{\\an4\\move({SL},{mid-60:.0f},{SL},{mid:.0f},0,{D}){NB}\\bord5\\3c&H00FFFFFF&\\1c&H002A5DE8&\\alpha&HFF&\\t(0,90,\\alpha&H00&){OUT}}}{num}")
    for n2,l in enumerate(L):
        yy=top+LH*n2+LH/2; dl=30*n2
        ev.append(f"Dialogue: 6,{ts(a)},{ts(b)},Base,,0,0,0,,{{\\an4\\move({TX+4},{yy+6+40:.0f},{TX+4},{yy+6:.0f},{dl},{dl+D})\\fnInter Display ExtraBold\\b0\\fs{FS}\\fsp-4\\1c&H000000&\\blur10\\bord0\\shad0\\alpha&HFF&\\t({dl},{dl+90},\\alpha&H48&){OUT}}}{l}")
        ev.append(f"Dialogue: 7,{ts(a)},{ts(b)},Base,,0,0,0,,{{\\an4\\move({TX},{yy+40:.0f},{TX},{yy:.0f},{dl},{dl+D})\\fnInter Display ExtraBold\\b0\\fs{FS}\\fsp-4\\1c&H00FFFFFF&\\bord0\\shad0\\alpha&HFF&\\t({dl},{dl+90},\\alpha&H00&){OUT}}}{l}")
    ev_sfx.append(('title',a+0.17-0.21))

# ---- Veri grafikleri: krem kart üzerinde sade, ölçekli grafik (göbek hizası)
CREAMP="&H00141010&"; INK="&H00FFFFFF&"; GREY="&H00D8D8D8&"; LGREY="&H00B0B0B0&"
def rr(w,h,r=34):
    k=0.5523*r
    return (f"m {r} 0 l {w-r} 0 b {w-r+k:.1f} 0 {w} {r-k:.1f} {w} {r} l {w} {h-r} b {w} {h-r+k:.1f} {w-r+k:.1f} {h} {w-r} {h} "
            f"l {r} {h} b {r-k:.1f} {h} 0 {h-r+k:.1f} 0 {h-r} l 0 {r} b 0 {r-k:.1f} {r-k:.1f} 0 {r} 0")
def poly(pts): return "m "+" l ".join(f"{x:.0f} {y:.0f}" for x,y in pts)
def rect(w,h): return f"m 0 0 l {w} 0 {w} {h} 0 {h}"
CHTOP=[]; CH=[]   # (a,b) grafikler: altyazı gizlenir
def T(lay,a,b,tags,txt): ev.append(f"Dialogue: {lay},{ts(a)},{ts(b)},Base,,0,0,0,,{{{tags}}}{txt}")
def panel(a,b,h,head):
    top=int(min(chin(a+0.3)+100,SB-10-h)); X0=SL; W=SRL-SL-12; CHTOP.append(top+h)
    FO="\\fad(160,200)"
    T(3,a,b,f"\\an7\\pos({X0+6},{top+14})\\p1\\bord0\\shad0\\1c&H000000&\\1a&HB0&\\blur24{FO}",rr(W,h)+"{\\p0}")
    T(4,a,b,f"\\an7\\move({X0},{top+18},{X0},{top},0,200)\\p1\\bord0\\shad0\\1c{CREAMP}\\1a&H5A&{FO}",rr(W,h)+"{\\p0}")
    T(5,a,b,f"\\an7\\move({X0+48},{top+18+34},{X0+48},{top+34},0,200)\\fnInter Display\\b0\\fs34\\fsp0\\1c{GREY}\\bord0\\shad0{FO}",head)
    CH.append((a,b)); return X0,top,W,FO
def txt(a,b,x,y,s,fs,col,st='b',an=7,dl=0,extra=""):
    fn={"b":"Inter Display\\b1","x":"Inter Display ExtraBold\\b0","r":"Inter Display\\b0"}[st]
    T(6,a,b,f"\\an{an}\\pos({x:.0f},{y:.0f})\\fn{fn}\\fs{fs}\\fsp{-fs*0.02:.1f}\\1c{col}\\bord0\\shad2\\4c&H000000&\\4a&H60&\\alpha&HFF&\\t({dl},{dl+120},\\alpha&H00&)\\fad(0,200){extra}",s)
W_CAP=SRL-SL-12-110
def bigcap(a,b,x,top,big,cap):
    txt(a,b,x,top+78,big,108,ORANGE,'x',7,120,"\\fscx112\\fscy112\\t(120,280,\\fscx100\\fscy100)")
    L=wrap(cap,40,W_CAP,'b')
    for j,l in enumerate(L): txt(a,b,x,top+206+j*48,l,40,INK,'b',7,260)
def slope(a,b,head,v0,v1,lab0,lab1,big,cap,series=None):
    """endeks/eğim grafiği: önceki 12 ay -> son 12 ay; y ekseni 0'dan başlar"""
    h=520; X0,top,W,FO=panel(a,b,h,head)
    gx0,gx1=X0+150,X0+W-270; gy0=top+h-62; gH=170
    series=series or [(v0,v1,ORANGE,lab0,lab1)]
    vmax=max(max(s[0],s[1]) for s in series)
    T(5,a,b,f"\\an7\\pos({gx0-40},{gy0})\\p1\\bord0\\shad0\\1c{LGREY}{FO}",rect(gx1-gx0+80,3)+"{\\p0}")
    txt(a,b,gx0,gy0+12,"önceki 12 ay",30,GREY,'r',8,150); txt(a,b,gx1,gy0+12,"son 12 ay",30,GREY,'r',8,150)
    for j,(s0,s1,col,l0,l1) in enumerate(series):
        y0=gy0-gH*s0/vmax; y1=gy0-gH*s1/vmax; dl=250+j*350
        dx,dy=gx1-gx0,y1-y0; n=(dx*dx+dy*dy)**.5; ox,oy=-dy/n*4,dx/n*4
        T(6,a,b,f"\\an7\\pos(0,0)\\p1\\bord0\\shad0\\1c{col}\\clip({gx0-20},{top},{gx0-20},{gy0+10})\\t({dl},{dl+600},\\clip({gx0-20},{top},{gx1+20},{gy0+10})){FO}",poly([(gx0+ox,y0+oy),(gx1+ox,y1+oy),(gx1-ox,y1-oy),(gx0-ox,y0-oy)])+"{\\p0}")
        for (xx,yy,dd) in [(gx0,y0,dl),(gx1,y1,dl+600)]:
            T(7,a,b,f"\\an5\\pos({xx},{yy:.0f})\\p1\\bord3\\3c{CREAMP}\\shad0\\1c{col}\\alpha&HFF&\\t({dd},{dd+80},\\alpha&H00&){FO}","m -11 0 b -11 -15 11 -15 11 0 b 11 15 -11 15 -11 0{\\p0}")
        txt(a,b,gx0-22,y0,l0,32,INK,'b',6,dl)
        txt(a,b,gx1+24,y1,l1,36,col if col!=LGREY else INK,'b',4,dl+600)
    bigcap(a,b,X0+48,top,big,cap)
def share(a,b,head,pct,big,cap,foot):
    """parça-bütün: 100'lük çubuk, %50 referans çizgisi"""
    h=480; X0,top,W,FO=panel(a,b,h,head)
    bx=X0+48; bw=W-96; by=top+340; bh=46
    T(5,a,b,f"\\an7\\pos({bx},{by})\\p1\\bord0\\shad0\\1c{LGREY}{FO}",rect(bw,bh)+"{\\p0}")
    T(6,a,b,f"\\an7\\pos({bx},{by})\\p1\\bord0\\shad0\\1c{ORANGE}\\fscx0\\t(250,900,0.6,\\fscx100){FO}",rect(bw*pct/100,bh)+"{\\p0}")
    mx=bx+bw/2
    T(7,a,b,f"\\an7\\pos({mx-2},{by-14})\\p1\\bord0\\shad0\\1c{INK}{FO}",rect(4,bh+28)+"{\\p0}")
    txt(a,b,mx,by+bh+22,"yarısı",30,GREY,'r',8,300)
    bigcap(a,b,bx,top,big,cap)
    txt(a,b,bx+bw,by+bh+22,foot,30,GREY,'r',9,400)
def growth(a,b,head,rows):
    """büyüme oranları: aynı ölçekte yatay çubuklar (0'dan)"""
    h=180+150*len(rows); X0,top,W,FO=panel(a,b,h,head)
    bx=X0+48; bw=W-300; vmax=max(r[1] for r in rows)
    for j,(t0,v,lab,col) in enumerate(rows):
        dl=max(150,int((t0-a)*1000)); y=top+110+j*150
        txt(a,b,bx,y,lab,38,INK,'b',7,dl)
        T(6,a,b,f"\\an7\\pos({bx},{y+56})\\p1\\bord0\\shad0\\1c{col}\\fscx0\\t({dl},{dl+600},0.6,\\fscx100){FO}",rect(bw*v/vmax,52)+"{\\p0}")
        txt(a,b,bx+bw*v/vmax+20,y+82,f"+%{v}",72,col if col!=LGREY else INK,'x',4,dl+500)

BWC="Brandwatch Consumer Research · Eki 2025–Eki 2026"
u15=uw('15'); w186=[m for m in u15 if '186' in m[2]][0]
slope(w186[0]-0.35,uend('15')+0.25,BWC,1.05,3.0,"≈1 mn","≈3 mn","+%186","“yapay zekâ mı yaptı?” konuşmaları")
w59=[m for m in uw('22q') if '59' in m[2]][0]
share(w59[0]-0.3,uend('23')+0.1,"Brandwatch anketi · 1.000+ pazarlamacı",59,"%59","yapay zekâ optimizasyonu 2027'yi şekillendirecek","n = 1.000+")
w150=[m for m in uw('38') if '150' in m[2]][0]
slope(ustart('38')+0.05,uend('38')+0.35,BWC,0,0,"","","+%150","minimalizm: olumsuz konuşma",
      series=[(100,156,LGREY,"100","konuşma +%56"),(100,250,ORANGE,"","olumsuz +%150")])
p19=[m for m in uw('43') if '19' in m[2]][0]; p32=[m for m in uw('44b') if '32' in m[2]][0]
growth(p19[0]-0.35,uend('44b')+0.1,BWC,[(p19[0]-0.35,19,"pop-up mağaza ziyaret paylaşımları (≈170 bin)",ORANGE),(p32[0]-0.1,32,"plak, kaset, CD konuşmaları",ORANGE)])
w52=[m for m in uw('50r') if '52' in m[2]][0]
growth(w52[0]-0.4,uend('50r')+0.15,BWC,[(w52[0]-0.4,52,"sosyal medya yorgunluğu",ORANGE),(w52[0]+0.3,33,"dijital detoks",LGREY)])
w49=[m for m in uw('51a') if '49' in m[2]][0]
share(w49[0]-0.3,uend('51cr')+0.1,"Brandwatch anketi · 1.000+ pazarlamacı",49,"%49","içeriğe 2-3 yıl öncesinden daha çok zaman ayırıyor","n = 1.000+")

# ---- Kartlar (göbek hizası, büyük; ağız/yüz asla kapanmaz) ve sağ sütun (boş duvar) öğeleri
from PIL import Image
C=A+'cards/'; G=[]
def ar_of(f): i=Image.open(f); return i.width/i.height
def card(a,b,img,src,nocur=False,maxw=SRL-SL):
    top=chin(a+0.5)+110; ar=ar_of(img)
    w=int(min(maxw,(SB-50-top)*ar)); h=w/ar
    G.append(dict(k='G3',a=a,b=b,img=img,w=w,cx=SCX,cy=int(top+h/2),src=src,nocur=nocur,belly=1))
def rounded(f,r=22):
    from PIL import ImageDraw
    o=C+'r_'+f.split('/')[-1].rsplit('.',1)[0]+'.png'
    im=Image.open(f).convert('RGBA'); im=im.resize((600,round(im.height*600/im.width)))
    m=Image.new('L',im.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,im.width-1,im.height-1),r*2,fill=255); im.putalpha(m); im.save(o); return o
def side(a,b,img=None,vid=None,vss=0,src='',w=300,cy=640,ar=None,k='S',y_top=None):
    w=min(w,260) if k=='V' else w; h=w/(ar if ar else ar_of(img)); cy=min(max(cy,ST_+20+h/2),SYL-80-h/2) if h<SYL-ST_-90 else cy
    rgt=SR if cy+h/2<=SYL else SRL
    g=dict(k=k,a=a,b=b,w=w,cx=int(rgt-w/2),cy=int(cy),src=src,nocur=True)
    if img: g['img']=img
    if vid: g.update(vid=vid,vss=vss,ar=ar)
    G.append(g)
BW="Kaynak: Brandwatch, Digital Marketing Trends 2027 raporu"
U2=uw('2')
def vcard(a,b,vid,ar,src,maxw=SRL-SL):
    top=chin(a+0.5)+110; w=int(min(maxw,(SB-50-top)*ar)); w-=w%2; h=w/ar
    G.append(dict(k='G3',a=a,b=b,vid=vid,vss=0.0,ar=ar,w=w,cx=SCX,cy=int(top+h/2),src=src,belly=1))
vcard(max(U2[0][0]-0.45,ustart('2')+0.06),uend('3')+0.05,A+'web/vid/bw_scroll.mp4',1290/1200,BW)
card(ustart('6')+0.1-0.45,uend('6b')+0.05,C+'bwr_exp.png',"Kaynak: Brandwatch, Digital Marketing Trends 2027 · UCL & Exeter deneyi")
# Prada: sağdaki boş duvarda alt alta dizilen kampanya görselleri
u7=uw('7'); pr=[m for m in u7 if 'prada' in m[2]][0]; elle=[m for m in u7 if m[2].startswith('elle')][0]
u8=uw('8'); ur=[m for m in u8 if m[2].startswith('üretim')][0]
PB=uend('8')+0.02
PR=[(pr[0]-0.1,A+'web/img/prada_hype_107.jpg'),(elle[0]-0.1,A+'web/img/prada_hype_104.jpg'),(ur[0]-0.1,A+'web/img/prada_hype_103.jpg')]
u9=uw('9'); dn=[m for m in u9 if m[2].startswith('dönüşüyor')][0]
PV_A=pr[0]-0.05; PV_B=dn[1]+0.3
for g in G:
    if g.get('belly') and g['a']<PV_A<g['b']: g['b']=PV_A
_top=max(chin(PV_A+0.05+0.1*i) for i in range(int((PV_B-PV_A)/0.1)))+150   # tüm aralıkta en alçak çene + pay: dudak asla kapanmaz
_w=min(SRL-SL,int((SB-50-_top)*1040/556)); _w-=_w%2; _h=_w*556/1040
G.append(dict(k='G3',a=PV_A,b=PV_B,vid=A+'web/vid/prada_bts_montage.mp4',vss=0.0,ar=1040/556,w=_w,cx=SCX,cy=int(_top+_h/2),src="Video: Prada, “Drawing Prada: Animated by Hand” · Holiday 2026 (sessiz)",belly=1,nocur=True))
print('PRADA VID',round(PV_A,2),round(PV_B,2),_w,int(_top))
y=ST_+20; Wp=115
for t_,f in PR:
    f=rounded(f); h=Wp/ar_of(f); side(t_,PB,img=f,w=Wp,cy=int(y+h/2),k='P'); print('PIMG',int(y),int(y+h)); y+=h+20
PR_SRC="Görseller: Prada, “Drawing Prada: Animated by Hand” · Holiday 2026"
# Kathryn Turner
u11=uw('11r'); kt=[m for m in u11 if 'kathryn' in m[2]][0]
side(kt[0]-0.3,ustart('12r')+0.05,img=A+'st/kt_vogue.png',w=330,cy=620,src="Fotoğraf: British Vogue",k='G10')
u12=uw('12r'); t300=[m for m in u12 if m[2].startswith('300')][0]
G.append(dict(k='V',a=ustart('12r')+0.08,b=t300[0]-0.4,vid=A+'web/vid/kt_7692333863531498774.mp4',vss=0.3,ar=0.5625,w=300,cx=SR-150,cy=ST_+20+267,src="Video: Kathryn Turner, M&S ürün geliştirme · TikTok @kathrynlturner (sessiz)",nocur=True))
card(t300[0]-0.45,uend('12r')+0.2,C+'kt_tiktok.png',"Kaynak: TikTok @kathrynlturner (Kasım 2026)")
card(ustart('17b')-0.35,uend('17b')+0.05,C+'bwr_dove.png',BW)
card(uend('17b')+0.05,uend('18')+0.25,C+'dove_bb.png',"Görsel: Dove / Ogilvy, “r/eal reviews” kampanyası",nocur=True)
u33=uw('33'); urn=[m for m in u33 if m[2].startswith('ürünlere')][0]
card(urn[0]-0.7-0.45,uend('33')+0.15,C+'vaseline.png',"Kaynak: Unilever, 2026")
u39=uw('39'); side(u39[0][0]+0.2,uend('40r')+0.1,vid=A+'web/vid/wendys_ig.mp4',vss=7.2,ar=0.5625,w=300,cy=640,src="Video: Wendy's · Instagram (sessiz)",k='V')
u45=uw('45r'); side(u45[0][0]-0.2,uend('46')+0.15,vid=A+'web/vid/apple_ig.mp4',vss=0.2,ar=0.5625,w=300,cy=640,src="Video: Apple Music · Instagram (sessiz)",k='V')

# 47'nin sonunda göz aşağı kayıyor: son ~1,4 sn tam ekran Apple Music görüntüsü (G7)
e47=uend('47'); a47=ustart('47y')+0.02; G.append(dict(k='F',a=a47,b=e47+0.02,vid=A+'web/vid/apple_ig.mp4',vss=round(6.0-((e47-1.45)-a47),2),ar=1080/1920,w=1080,cx=540,cy=960,src="Video: Apple Music · Instagram",nocur=True))
# ---- kaynak satırı (en altta, ince)
SRCS=[]
def src_pos(g):
    h=g['w']/(g['ar'] if g.get('ar') else ar_of(g['img'])) if (g.get('ar') or g.get('img')) else 0
    if g['k']=='F': return (SCX,SB-30,5,SRL-SL)
    if g.get('belly'): return (SCX,int(min(g['cy']+h/2+22,SB-40)),5,SRL-SL)
    return (int(g['cx']+g['w']/2),int(g['cy']+h/2+14),9,g['w']+20)
def source(a,b,text,pos): SRCS.append([a,b,text,pos])
for g in G:
    if g.get('src'): source(g['a']+(0 if g.get('nocur') else 0.45),g['b'],g['src'],src_pos(g))
_pl=[g for g in G if g['k']=='P']; _pg=max(_pl,key=lambda g:g['cy'])
source(PR[0][0],PB,PR_SRC,src_pos(_pg))
for (a,b),pt in []: source(a,b,"Kaynak: Brandwatch, Digital Marketing Trends 2027",(SCX,int(min(pt+22,SB-40)),5,SRL-SL))
SRCS.sort(key=lambda r:r[0])
merged=[]
for a,b,t,pos in SRCS:
    if merged and merged[-1][2]==t and a<=merged[-1][1]+0.3: merged[-1][1]=max(merged[-1][1],b)
    else: merged.append([a,b,t,pos])
def swrap(t,fs,mw):
    out=[];cur=''
    for w in t.split(' '):
        c=(cur+' '+w).strip()
        if cur and width(c,'b',fs)>mw: out.append(cur); cur=w
        else: cur=c
    return out+[cur]
for k,(a,b,t,(x,y,an,mw)) in enumerate(merged):
    if k+1<len(merged): b=min(b,merged[k+1][0]-0.05)
    fs=34 if an==5 else 28
    L=swrap(t,fs,mw-40)
    hb=len(L)*fs*1.25
    y=int(min(y,SB-8-hb))
    if an==9 and y+hb>SYL-10: x=min(x,SRL-6)
    tag=f"\\an{8 if an==5 else 9}\\pos({x},{y})"
    ev.append(f"Dialogue: 5,{ts(a+0.15)},{ts(b)},Base,,0,0,0,,{{{tag}\\fnInter Display Light\\b0\\fs{fs}\\fsp0\\q2\\1c&H00FFFFFF&\\bord0\\shad2\\4c&H000000&\\4a&H40&\\fad(200,180)}}"+"\\N".join(L))

def piece_end(uid): i=[k for k,p in enumerate(P) if p['id']==uid][0]; return ST[i]+DU[i]
fz=[m for m in uw('42b') if low(m[2]).startswith('fiziksel')][0]
BLUR=[(ustart('19')+0.02,piece_end('20')-0.06,['reklamınıza']),(ustart('42a')+0.02,fz[1]+0.06,['fiziksel'])]
# ---- ÜST YAZI (sağ üst): maddenin özü, örnek cümleleri ve kapanış — altyazı yerine
RZ_P=['9','13r','16','17a','17b','18','25','26','27','28','31','32','33','34','35a','35b','41a','41b','47y','47','55r']
from rz import fit_fs
RZW=[]
for m in M:
    if m[3] in RZ_P: RZW.append(m)
# kapanış: ilk yarı altta kalsın ("Yapay zekâyı ne kadar iyi kullandığımız kadar,")
u55=uw('55r'); bas=[m for m in u55 if m[2].startswith('başka')][0]
RZW=[m for m in RZW if not (m[3]=='55r' and m[0]<bas[0]-0.01)]
RZSET={id(m) for m in RZW}
def is_key(w):
    c=low(w).strip('.,?!…')
    return any(c.startswith(x) for x in ['şeffaf','haber','uzman','tüketici yorum','başkaları','dinlemek','portföy','hissettir','taklit','emeğ','yan masa','reddit','olumsuz','laboratuvar','milyonlarca','ürünlere','hangi marka'])
# cümle blokları
blocks=[];cur=[]
for m in RZW:
    if cur and (m[0]-cur[-1][1]>1.2 or re.search(r'[.?!]$',cur[-1][2])): blocks.append(cur); cur=[]
    cur.append(m)
if cur: blocks.append(cur)
TITLE_SPANS=[(a,a+2.6) for _,a,_ in TT]
RZ_SPANS=[]
for bi,bl in enumerate(blocks):
    t0=bl[0][0]-0.05; nxt=blocks[bi+1][0][0]-0.08 if bi+1<len(blocks) else 1e9
    t1=min(bl[-1][1]+0.9,nxt)
    for a_,b_,_ in BLUR:
        if t0<a_<t1: t1=a_-0.1
    SPLIT=ustart('29')-0.02   # seri bölme noktası (Part 1 | Part 2)
    if t0<SPLIT<t1: t1=SPLIT-0.02
    for a_,b_ in CH: 
        if t0<a_<t1: pass
    title_on=any(a_<t1 and t0<b_ for a_,b_ in TITLE_SPANS)
    x0,W,top,bot=zone(t0,t1,title_on,pid=bl[0][3])
    # satırlar: küçük kelimeler sonrakine yapışır, satır en çok 3 kelime ve punto >= 70
    words=[(caps(m[2].strip(',.…')),m[0]) for m in bl]
    lines=[];i=0
    while i<len(words):
        txt,t=words[i]; j=i+1
        while j<len(words):
            cand=txt+' '+words[j][0]
            if (low(txt).strip('?!') in SMALL and fit_fs(cand,W,EM)>=58) or (len(cand.split())<=3 and fit_fs(cand,W,EM)>=74): txt=cand; j+=1
            else: break
        lines.append([txt,t,0]); i=j
    keyed=False
    for LN in lines:
        if not keyed and any(is_key(w) for w in LN[0].split()): LN[2]=1; keyed=True
    # sayfalara böl (yükseklik taşarsa)
    page=[];pages=[]
    for LN in lines:
        test,h=layout([tuple(x) for x in page+[LN]],x0,W,top,EM,hi=140)
        if h>bot-top and page: pages.append(page); page=[LN]
        else: page.append(LN)
    if page: pages.append(page)
    if len(pages)>1 and len(pages[-1])==1 and len(pages[-2])>=3: pages[-1].insert(0,pages[-2].pop())
    for pi,pg in enumerate(pages):
        pa=pg[0][1]-0.05; pb=pages[pi+1][0][1]-0.08 if pi+1<len(pages) else t1
        items,_=layout([tuple(x) for x in pg],x0,W,top,EM,hi=140)
        RZ_EMIT(items,pb)
        print('RZ',round(pa,2),x0,W,[(it[0],it[1]) for it in items])
        RZ_SPANS.append((pa,pb))
tk=[m for m in u55 if m[2].startswith('taklit')]
if tk: ev_sfx.append(('title',tk[0][0]+0.12-0.21))

# ---- BAKIŞ KAPATMA: bulanık arka plan + ortada büyük yazı (ses aynen kalır)
BLURSET=set()
for a,b,keys in BLUR:
    ws=[m for m in M if a-0.1<=m[0]<b-0.1]
    for m in ws: BLURSET.add(id(m))
    words=[(caps(m[2].strip(',.…')),m[0]) for m in ws]
    lines=[];i=0
    while i<len(words):
        txt,t=words[i]; j=i+1
        while j<len(words):
            cand=txt+' '+words[j][0]
            isk=lambda w: low(w).strip('?!.,').startswith(tuple(keys))
            if isk(words[j][0]) and keys==['fiziksel']: break
            if low(txt).strip('?!.') in SMALL or (len(cand.split())<=2 and fit_fs(cand,900,EM)>=120): txt=cand; j+=1
            else: break
        k_=1 if any(low(w).strip('?!.,').startswith(tuple(keys)) for w in txt.split()) else 0
        lines.append((txt,t,k_)); i=j
    _,h=layout(lines,SL+10,SRL-SL-30,0,EM,hi=200)
    items,_=layout(lines,SL+10,SRL-SL-30,int(max(ST_+30,600-h/2)),EM,hi=200)   # başlık göbekte: blur yazısı üstte
    RZ_EMIT(items,b)
    ev_sfx.append(('whoosh',a-0.12))
    print('BLUR',round(a,2),round(b,2),[(it[0],it[1]) for it in items])

# ---- altyazılar (göbek hizası, büyük)
def subtitles():
    NOSHOW=[(a_,a_+2.6) for _,a_,_ in TT]+[EVT['q'],(g14a,g14b),(ustart('29')-0.02,ustart('29')-0.01)]+[(a,b) for a,b,_ in BLUR]+[(g['a'],g['b']) for g in G if g['k']=='F']+CH+[((g['a']+(0 if g.get('nocur') else 0.45)),g['b']) for g in G if g.get('belly')]
    def hidden(t): return any(a-0.05<=t<b for a,b in NOSHOW)
    words=[m for m in M if not hidden(m[0]) and id(m) not in RZSET and id(m) not in BLURSET]
    cl=[];cur=[]
    for m in words:
        if cur and (m[0]-cur[-1][1]>0.35 or len(cur)>=4 or re.search(r'[.?!,…]$',cur[-1][2]) or m[3]!=cur[-1][3] and re.search(r'[.?!]$',cur[-1][2])): cl.append(cur); cur=[]
        cur.append(m)
    if cur: cl.append(cur)
    for k,c in enumerate(cl):
        nxt=cl[k+1][0][0] if k+1<len(cl) else c[-1][1]+0.6
        end=min(nxt, c[-1][1]+1.0)
        for a,b in NOSHOW:
            if c[0][0]<a<end: end=a
        toks=[]; key_used=False
        for m in c:
            t_=caps(m[2].strip(',.…')); core=low(t_).strip('?!')
            k_=any(core.startswith(x) for x in KEY) and not key_used
            if k_: toks.append((m[0],t_,'x',XL if len(core)<=9 else L_,YELLOW if core.startswith('sarı') else ORANGE)); key_used=True
            elif core in SMALL: toks.append((m[0],t_,'b',S_,WHITE))
            else: toks.append((m[0],t_,'b',M_,WHITE))
        lines=[]; i=0
        while i<len(toks):
            if toks[i][3]>=L_: lines.append(toks[i:i+1]); i+=1
            else:
                j=i+1
                if j<len(toks) and toks[j][3]<L_ and width(toks[i][1]+' '+toks[j][1],'b',M_)<SRL-SL-40: j+=1
                lines.append(toks[i:j]); i=j
        offs=[-30,20,60,-10]
        cluster(subtop(c[0][0]),end,[(offs[n%4],l) for n,l in enumerate(lines)])
subtitles()

# ---- ses efektleri (konuşmaya gömülü): telefon, hayal, radyo
def span(uid,pad=0.04): w=uw(uid); return [round(w[0][0]-pad,3),round(w[-1][1]+pad,3)]
FX=[['dream']+span('13r'),  # girişte radyo YOK (v9, Aysun)
    ['phone']+span('20')]   # Part 2 başındaki radyo kaldırıldı (Aysun: giriş kartı + radyo = 3 ayrı ses)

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
# çakışma kontrolü (göbek bölgesi)
spans=[(a,b,'chart') for a,b in CH]+[((g['a']+(0 if g.get('nocur') else 0.45)),g['b'],str(g.get('img',g.get('vid',g.get('kind','x')))).split('/')[-1]) for g in G if g.get('belly')]+[(g14a,g14b,'g14'),(EVT['q'][0],EVT['q'][1],'q')]
spans.sort()
for x,y_ in zip(spans,spans[1:]):
    if y_[0]<x[1]-0.05: print('ÇAKIŞMA',x,y_)
sides=sorted([(g['a'],g['b'],g['k']) for g in G if not g.get('belly') and g['k']!='P'])
for x,y_ in zip(sides,sides[1:]):
    if y_[0]<x[1]-0.05: print('SAĞ ÇAKIŞMA',x,y_)
for g in G:
    for a_,b_,_ in BLUR:
        if g['a']<a_<g['b']: g['b']=a_-0.05
for g in G:
    if g.get('belly') or g.get('cx',540)<700: continue
    for a,b in RZ_SPANS:
        if g['a']<a<g['b']: g['b']=a-0.02
# ---- SORU ANLARINDA ÇARPICI YAKINLAŞMA (Aysun): iki kademe, yüz merkezli, sonunda kesme gibi geri döner; her kademede swish vuruşu
ZOOM=[]
def zoom(a,b,steps,pid):
    f=FP[pid]; px=int((f[2]+f[3])/2); py=int((f[4]+f[1])/2)
    ZOOM.append(dict(a=round(a,3),b=round(b,3),steps=[(round(t,3),z) for t,z in steps],px=px,py=py))
    for t,z in steps: ev_sfx.append(('zoom',t-0.06))
zoom(98.66,100.36,[(98.66,1.12),(99.56,1.25)],'30')     # "Peki ürün geliştirme süreçlerimizde"
zoom(179.92,180.95,[(179.92,1.12),(180.46,1.25)],'53b')  # "çok ilginç değil mi?"
json.dump(dict(ZOOM=ZOOM,MUTE=[],BLUR=[(a,b) for a,b,_ in BLUR],SFX=sorted(ev_sfx,key=lambda x:x[1]),FX=FX,G=G,g14=[g14a,g14b],TOT=TOT,TT=TT),open(A+'events.json','w'),indent=0)
print('TOT',round(TOT,2))
for n,a,t in TT: print('başlık',n,a,t)
print('FX',FX); print('SFX',ev_sfx)

for g in G:
    if g.get('belly'): continue
    for a,b in RZ_SPANS:
        if g['a']<b and a<g['b']: print('OVERLAP',g.get('img',g.get('vid',g.get('kind'))),round(g['a'],2),round(g['b'],2),round(a,2),round(b,2),g.get('cx'),g.get('cy'))
