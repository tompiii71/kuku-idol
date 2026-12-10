import sys,numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage
src,dst=sys.argv[1],sys.argv[2]
im=np.asarray(Image.open(src).convert('RGB')).astype(float)
H,W,_=im.shape
border=np.concatenate([im[0],im[-1],im[:,0],im[:,-1]])
bg=np.median(border,axis=0)
d=np.sqrt(((im-bg)**2).sum(-1))
cand=d<float(sys.argv[3]) if len(sys.argv)>3 else d<28
lab,n=ndimage.label(cand)
edge=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
bgm=np.isin(lab,list(edge))
fg=~bgm
fg=ndimage.binary_opening(fg,iterations=2)
lab2,n2=ndimage.label(fg);sizes=ndimage.sum(fg,lab2,range(1,n2+1))
keep=np.isin(lab2,1+np.where(sizes>3000)[0])
keep=ndimage.binary_fill_holes(keep)
a=Image.fromarray((keep*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
out=Image.open(src).convert('RGBA');out.putalpha(a)
bb=a.getbbox();out=out.crop((max(0,bb[0]-10),max(0,bb[1]-10),min(W,bb[2]+10),min(H,bb[3]+10)))
out.save(dst,'WEBP',quality=88,method=6);print(dst,out.size,'bg',bg)
