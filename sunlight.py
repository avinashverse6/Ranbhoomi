"""Dhara offline image pipeline. Reads the credited Poly Haven RGBE sky and ground scans."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageFilter,ImageOps,ImageEnhance
import io
D=Path("data")
def sky():
 with (D/'kloofendal_48d_partly_cloudy_puresky.hdr').open('rb') as f:
  while f.readline().strip(): pass
  _,H,_,W=f.readline().split();h=int(H);w=int(W)
  data=np.empty((h,4,w),np.uint8)
  for row in data:
   assert f.read(4)==bytes([2,2,w>>8,w&255])
   for ch in row:
    x=0
    while x<w:
     n=f.read(1)[0]
     if n>128:
      n-=128;ch[x:x+n]=f.read(1)[0]
     else:ch[x:x+n]=np.frombuffer(f.read(n),'B')
     x+=n
  hdr=np.moveaxis(data[:,:3],1,2)*np.exp2(data[:,3,:,None].astype(float)-136)
  hdr=hdr/np.percentile(hdr[:h//2],90)
  y,x=np.mgrid[0:512,0:512]/255.5-1
  o=np.ones_like(x)
  with open('assets/sky','wb') as out:
   for a,b,c in [(o,-y,-x),(-o,-y,x),(x,o,y),(x,-o,-y),(x,-y,o),(-x,-y,-o)]:
    u=((np.arctan2(c,a)/np.pi*.5+.5)*w).astype(int)%w
    elevation=np.arctan2(b,np.hypot(a,c))
    v=((.5-elevation/np.pi)*h).astype(int).clip(0,h//2-6)
    radiance=hdr[v,u]
    color=np.clip(radiance/(radiance+.68)*[.67,.88,1.14],0,1)
    mist=np.clip(1-elevation/.22,0,1)[:,:,None]
    color=color*(1-mist)+mist*[.48,.60,.68]
    out.write(np.uint8(np.dstack([color,o])*255).tobytes())
def scan(name,scale,tone):
 im=Image.open(D/(name+'.jpg')).convert('RGB').resize((scale,scale))
 a=np.array(im,dtype='f')
 return Image.fromarray(np.uint8(np.clip(a/a.mean((0,1))*tone,0,255)))
def repeat(im,n):
 return Image.fromarray(np.tile(np.asarray(im),(n,n,1)))
def palette():
 global meadow,track,shore,stone,tilled
 meadow=repeat(scan('grass_ground',128,[123,138,78]),8)
 track=repeat(scan('grass_path_2',256,[189,148,103]),4)
 shore=repeat(scan('ganges_river_pebbles',128,[176,161,135]),8)
 stone=repeat(scan('rocky_terrain_02',256,[142,129,113]),4)
 tilled=repeat(scan('brown_mud_03',128,[143,111,69]),8)
def paint(grid,ground,slope,i):
 z,x=divmod(i,20);sub=np.s_[z*25:z*25+26,x*25:x*25+26]
 tile=grid[sub];h=ground[sub];k=tile['surface']
 def mask(a):
  im=Image.fromarray(np.uint8(np.clip(a*255.,0,255)))
  return im.resize((1024,1024),Image.Resampling.BICUBIC,box=(.5,.5,25.5,25.5))
 layer=Image.composite(tilled,meadow,mask(k>1))
 layer.paste(stone,(0,0),mask((slope[sub]-.14)*3.6))
 layer.paste(shore,(0,0),mask((2.2-h)*.65))
 layer.paste(track,(0,0),mask(k==1))
 # Separate districts share scan phase; the low-frequency survey colours vary independently.
 buf=io.BytesIO();layer.save(buf,format="JPEG",quality=87,subsampling=2)
 return buf.getvalue()
def foliage(im):
 rgba=np.array(im.convert('RGBA'),float)
 rgb=rgba[:,:,:3]
 rgb[:]=np.clip(rgb*[1.22,1.52,1.19]+[27,38,22],0,255)
 rgba[:,:,3]=np.clip(rgba[:,:,3]*1.25,0,255)
 return Image.fromarray(rgba.astype('B'))
