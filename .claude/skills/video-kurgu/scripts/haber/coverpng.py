import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
bg,out,png=sys.argv[1:4]; lines=sys.argv[4:]
F=ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Regular.otf',68)
OR=(232,93,42,255); px,py,gap,r=34,20,12,24
W=1080; cap=F.getbbox('Hg'); lh=(cap[3]-cap[1])+2*py
H=len(lines)*lh+(len(lines)-1)*gap+40
im=Image.new('RGBA',(W,H),(0,0,0,0)); sh=Image.new('RGBA',(W,H),(0,0,0,0))
d=ImageDraw.Draw(im); ds=ImageDraw.Draw(sh); y=10
for l in lines:
    w=F.getlength(l); x0=(W-w)/2-px; x1=(W+w)/2+px
    ds.rounded_rectangle((x0+4,y+8,x1+4,y+lh+8),r,fill=(0,0,0,90))
    d.rounded_rectangle((x0,y,x1,y+lh),r,fill=OR)
    d.text((W/2,y+lh/2),l,font=F,fill=(255,255,255,255),anchor='mm'); y+=lh+gap
sh=sh.filter(ImageFilter.GaussianBlur(8)); sh.alpha_composite(im); sh.save(png)
B=Image.open(bg).convert('RGBA'); B.alpha_composite(sh,(0,int(sys.argv[0:1] and 270)))
B.convert('RGB').save(out,quality=95)
