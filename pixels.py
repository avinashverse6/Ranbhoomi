from PIL import Image
import numpy as np,sys
im=Image.open(sys.argv[1]).convert("RGB")
w,h=im.size
a=np.asarray(im.crop((w*.29,h*.24,w*.71,h*.74))).astype(float)
variation=a.std(axis=(0,1)).mean()
black=(a.max(axis=2)<12).mean()
print('Central region colour deviation %.2f dark fraction %.3f'%(variation,black))
assert variation>6 and black<.48 and w>h
