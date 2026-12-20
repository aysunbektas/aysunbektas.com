import sys
from PIL import Image, ImageDraw, ImageFont
out=sys.argv[1]; lines=sys.argv[2:]
F=ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf',62)
OR=(232,93,42,255); px,py,gap,r=30,16,10,22
W=1080; ws=[F.getlength(l) for l in lines]; asc,desc=F.getmetrics(); cap=F.getbbox('Hg')
lh=(cap[3]-cap[1])+2*py
H=len(lines)*lh+(len(lines)-1)*gap+40
im=Image.new('RGBA',(W,H),(0,0,0,0)); sh=Image.new('RGBA',(W,H),(0,0,0,0))
d=ImageDraw.Draw(im); ds=ImageDraw.Draw(sh)
y=10
for l,w in zip(lines,ws):
    x0=(W-w)/2-px; x1=(W+w)/2+px
    ds.rounded_rectangle((x0+4,y+8,x1+4,y+lh+8),r,fill=(0,0,0,90))
    d.rounded_rectangle((x0,y,x1,y+lh),r,fill=OR)
    d.text((W/2,y+lh/2),l,font=F,fill=(255,255,255,255),anchor='mm')
    y+=lh+gap
from PIL import ImageFilter
sh=sh.filter(ImageFilter.GaussianBlur(8)); sh.alpha_composite(im); sh.save(out); print(max(ws)+2*px)
