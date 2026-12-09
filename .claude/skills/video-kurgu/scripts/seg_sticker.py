import sys,numpy as np,mediapipe as mp
from PIL import Image,ImageFilter
from scipy import ndimage
A='/tmp/claude-0/s/797914534803/scratchpad/ai/'
src,out=sys.argv[1],sys.argv[2]
im=Image.open(src).convert('RGB')
opt=mp.tasks.vision.ImageSegmenterOptions(base_options=mp.tasks.BaseOptions(model_asset_path=A+'models/selfie_mc.tflite'),output_confidence_masks=True)
seg=mp.tasks.vision.ImageSegmenter.create_from_options(opt)
r=seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.asarray(im)))
bg=np.squeeze(r.confidence_masks[0].numpy_view())
fg=(1-bg)>0.5
lab,n=ndimage.label(fg); s=ndimage.sum(fg,lab,range(1,n+1)); fg=lab==(np.argmax(s)+1)
fg=ndimage.binary_fill_holes(fg)
alpha=Image.fromarray((fg*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5))
gray=im.convert('L').point(lambda v:min(255,max(0,int((v-128)*1.12+128))))
person=Image.merge('RGBA',(gray,gray,gray,alpha))
border=ndimage.binary_dilation(fg,iterations=max(6,im.width//60))
bal=Image.fromarray((border*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))
W,H=im.size; c=Image.new('RGBA',(W,H),(255,255,255,0)); c=Image.composite(Image.new('RGBA',(W,H),(255,255,255,255)),c,bal); c.alpha_composite(person)
c.crop(c.getbbox()).save(out); print('ok',c.getbbox(),im.size)
