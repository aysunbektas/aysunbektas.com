from PIL import Image,ImageDraw,ImageFont,ImageFilter
import sys
FD='/usr/share/fonts/opentype/inter/'
def rcard(src,out,W=1248):
    p=Image.open(src).convert('RGB'); p=p.resize((W,round(p.height*W/p.width)))
    HD=118; pad=0
    H=HD+p.height
    c=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(c)
    d.rounded_rectangle((0,0,W-1,H-1),36,fill=(250,250,250,255))
    c.paste(p,(0,HD))
    m=Image.new('L',(W,H),0); ImageDraw.Draw(m).rounded_rectangle((0,0,W-1,H-1),36,fill=255); c.putalpha(m)
    d=ImageDraw.Draw(c)
    d.ellipse((56,44,86,74),fill=(141,198,63))
    fb=ImageFont.truetype(FD+'InterDisplay-Bold.otf',40); fr=ImageFont.truetype(FD+'InterDisplay-Regular.otf',36)
    d.text((104,38),"Brandwatch",font=fb,fill=(40,40,48))
    x=104+d.textlength("Brandwatch",font=fb)+22
    d.text((x,42),"Digital Marketing Trends 2027 · Rapor",font=fr,fill=(120,120,130))
    d.line((56,HD-4,W-56,HD-4),fill=(225,225,230),width=3)
    # gölge
    S=40; o=Image.new('RGBA',(W+2*S,H+2*S),(0,0,0,0))
    sh=Image.new('L',(W+2*S,H+2*S),0); ImageDraw.Draw(sh).rounded_rectangle((S,S+10,S+W,S+H+10),36,fill=120)
    o.putalpha(sh.filter(ImageFilter.GaussianBlur(18))); o=Image.composite(o,Image.new('RGBA',o.size,(0,0,0,0)),o.split()[3])
    o.paste(c,(S,S),c); o.save(out)
B='/tmp/claude-0/s/797914534803/scratchpad/bw/'
for k in ['introA','intro']: rcard(B+f'n_{k}.png',f'cards/bwr_{k}.png')
