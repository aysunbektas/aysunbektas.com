# sadece bordo duvarı zenginleştir, cilt tonuna ve kontrastına dokunma, gömleği nötr-temiz beyaz yap
import numpy as np, colorsys, sys
N=33; out=open(sys.argv[1],'w'); out.write(f'LUT_3D_SIZE {N}\n')
def sm(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
for bi in range(N):
  for gi in range(N):
    for ri in range(N):
      r,g,b=ri/(N-1),gi/(N-1),bi/(N-1)
      h,s,v=colorsys.rgb_to_hsv(r,g,b); hd=h*360; hd=hd-360 if hd>180 else hd   # -180..180
      # bordo: ton -25..8°, doygun, orta-koyu
      wm=(1-sm(hd,8,15))*sm(hd,-35,-22)*sm(s,0.18,0.32)*(1-sm(v,0.62,0.78))
      s2=min(1,s*(1+0.16*wm)); v2=v*(1-0.05*wm); hd2=hd-2*wm
      r2,g2,b2=colorsys.hsv_to_rgb((hd2%360)/360,s2,v2)
      # gömlek: parlak ve az doygun → camgöbeği kaymasını nötrle, tepede yumuşak omuz
      nm=sm(v,0.72,0.86)*(1-sm(s,0.10,0.2))
      r2+=0.012*nm; b2-=0.004*nm
      sh=lambda x: x if x<0.9 else 0.9+(x-0.9)*0.85
      r2,g2,b2=[x*(1-nm)+sh(x)*nm for x in (r2,g2,b2)]
      out.write(f'{min(max(r2,0),1):.5f} {min(max(g2,0),1):.5f} {min(max(b2,0),1):.5f}\n')
