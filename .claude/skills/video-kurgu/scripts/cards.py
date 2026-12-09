from PIL import Image, ImageDraw
import json,sys
A='/tmp/claude-0/s/797914534803/scratchpad/ai/'
C={ # name: (file, box x0,y0,x1,y1)
 'bw':('web/shots/bw.png',(0,420,1080,1300)),
 'bwblog':('web/shots/bw_blog_2.png',(0,1180,1080,1900)),
 'prada_lp':('web/shots/prada_lp.png',(0,150,1080,1000)),
 'kt_cityam':('web/shots/kt_cityam.png',(0,230,1080,1060)),
 'kt_tiktok':('web/shots/kt_tiktok.png',(80,150,1080,920)),
 'dove_mdive':('web/shots/dove_mdive.png',(0,80,1080,900)),
 'vaseline':('web/shots/vaseline.png',(0,200,1080,1200)),
 'wendys_fox':('web/shots/wendys_fox.png',(0,350,1080,1000)),
 'wendys_dex':('web/shots/wendys_dexerto.png',(0,350,1080,1300)),
 'apple_9to5':('web/shots/apple_9to5.png',(0,350,1080,1400)),
 'apple_wp':('web/shots/apple_wp.png',(0,350,1080,1400)),
}
def card(name,W=620,R=26):
    f,b=C[name]; im=Image.open(A+f).convert('RGB').crop(b)
    im=im.resize((W,round(im.height*W/im.width)),Image.LANCZOS)
    m=Image.new('L',im.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,im.width-1,im.height-1),R,fill=255)
    out=im.convert('RGBA'); out.putalpha(m); out.save(A+f'cards/{name}.png'); return out
names=sys.argv[1:] or list(C)
ims=[card(n) for n in names]
W=sum(i.width for i in ims)//1+20*len(ims); H=max(i.height for i in ims)
S=Image.new('RGB',(W,H),(60,60,60)); x=0
for i in ims: S.paste(i,(x,0),i); x+=i.width+20
S.thumbnail((2400,2400)); S.save(A+'look/cards.jpg',quality=80)

def photo(name,f,ar=1.0,fx=0.5,fy=0.5,W=620,R=26):
    im=Image.open(A+f).convert('RGB'); w,h=im.size
    if w/h>ar: nw=int(h*ar); x0=int((w-nw)*fx); im=im.crop((x0,0,x0+nw,h))
    else: nh=int(w/ar); y0=int((h-nh)*fy); im=im.crop((0,y0,w,y0+nh))
    im=im.resize((W,round(W/ar)),Image.LANCZOS)
    m=Image.new('L',im.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,im.width-1,im.height-1),R,fill=255)
    o=im.convert('RGBA'); o.putalpha(m); o.save(A+f'cards/{name}.png')
