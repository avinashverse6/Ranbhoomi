from PIL import Image
import numpy as np,sys
im=Image.open(sys.argv[1]).convert("RGB")
w,h=im.size
a=np.asarray(im.crop((w*.29,h*.24,w*.71,h*.74))).astype(float)
variation=a.std(axis=(0,1)).mean()
black=(a.max(axis=2)<12).mean()
print('Central region colour deviation %.2f dark fraction %.3f'%(variation,black))
assert variation>6 and black<.48 and w>h
# The market and camp views must contain warm earth away from HUD controls.
# A fog-coloured frame with a few black fragments can pass a variance-only test.
r,g,b=np.moveaxis(a,2,0)
earth=((r>b+22)&(g>b+9)&(r>65)&(r<240)).mean()
print('Market earth fraction',round(earth,4))
assert earth>.04
