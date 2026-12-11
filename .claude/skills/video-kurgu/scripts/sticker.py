import sys, numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
src, out = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGB"); a = np.asarray(im).astype(float)
H,W,_ = a.shape; cy,cx,r = 782,636,478  # circle from screenshot
yy,xx = np.mgrid[:H,:W]; incircle = (yy-cy)**2+(xx-cx)**2 < (r-4)**2
bg = np.array([236,236,236.])
dist = np.sqrt(((a-bg)**2).sum(2))
light = (dist < 38) & (a.min(2) > 200)
cand = light & incircle
lab,_ = ndimage.label(cand)
# background = light regions touching the circle edge
edge = incircle & ~ndimage.binary_erosion(incircle, iterations=6)
ids = set(np.unique(lab[edge & cand])) - {0}
bgmask = np.isin(lab, list(ids))
fg = incircle & ~bgmask
fg = ndimage.binary_opening(fg, iterations=2); fg = ndimage.binary_fill_holes(fg)
lab2,n = ndimage.label(fg); sizes = ndimage.sum(fg, lab2, range(1,n+1)); fg = lab2 == (np.argmax(sizes)+1)
alpha = Image.fromarray((fg*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
gray = im.convert("L").point(lambda v: min(255,int((v-128)*1.12+128)))  # siyah-beyaz, hafif kontrast
person = Image.merge("RGBA",(gray,gray,gray,alpha))
# beyaz sticker kenarı
border = ndimage.binary_dilation(fg, iterations=16)
bal = Image.fromarray((border*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))
canvas = Image.new("RGBA",(W,H),(255,255,255,0)); white = Image.new("RGBA",(W,H),(255,255,255,255))
canvas = Image.composite(white, canvas, bal); canvas.alpha_composite(person)
bb = canvas.getbbox(); canvas.crop(bb).save(out); print("ok", bb)
