# Sağ üst "üst yazı" motoru: sıkı satır aralıklı, satır satır efektle gelen yazı yığını
from PIL import ImageFont
FDX='/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf'
_fc={}
def _font(px):
    if px not in _fc: _fc[px]=ImageFont.truetype(FDX,px)
    return _fc[px]
def ink(text,fs,EM,sp=-0.045):
    f=_font(round(fs*EM)); l,t,r,b=f.getbbox(text,anchor='la')
    w=f.getlength(text)+sp*fs*len(text)
    return w,t,b
def fit_fs(text,W,EM,lo=54,hi=150):
    w,_,_=ink(text,100,EM); return max(lo,min(hi,100*W/w))
GAP=14   # satırlar arası mürekkep boşluğu (harfler değmez, ama çok yakın)
def layout(lines,x0,W,top,EM,hi=150):
    """lines: [(text,start_time,color_key)] -> [(text,fs,x,y_pos,t,key)], toplam yükseklik"""
    out=[]; y=top
    for txt,t,key in lines:
        fs=fit_fs(txt,W,EM,hi=hi); w,it,ib=ink(txt,fs,EM)
        ypos=y-it; out.append((txt,round(fs),x0,round(ypos),t,key)); y+= (ib-it)+GAP
    return out,y-GAP-top
