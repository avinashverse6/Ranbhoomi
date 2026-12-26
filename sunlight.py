"""Dhara offline image pipeline. Reads the credited Poly Haven RGBE sky and ground scans."""
from math import sin,cos
from pathlib import Path
import numpy as np
from PIL import Image,ImageFilter,ImageOps,ImageEnhance,ImageDraw,ImageChops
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
 global layers
 layers={}
 for res in (1024,2048):
  layers[res]=[repeat(scan(file,res//count,color),count) for file,count,color in [
   ('grass_ground',12 if res%12==0 else 8,[113,126,68]),('grass_path_2',8,[156,121,83]),
   ('ganges_river_pebbles',8,[153,143,119]),('rocky_terrain_02',4,[120,115,103]),
   ('brown_mud_03',12 if res%12==0 else 8,[129,102,63])]]
def paint(grid,ground,slope,i,objects):
 z,x=divmod(i,20);sub=np.s_[z*25:z*25+26,x*25:x*25+26]
 tile=grid[sub];h=ground[sub];k=tile['surface']
 res=2048 if any(o[0] in (6,7,10) for o in objects[i]) or i in (166,146,173,174,233,234) else 1024
 meadow,track,shore,stone,tilled=layers[res]
 def mask(a):
  im=Image.fromarray(np.uint8(np.clip(a*255.,0,255)))
  return im.resize((res,res),Image.Resampling.BICUBIC,box=(.5,.5,25.5,25.5))
 layer=Image.composite(tilled,meadow,mask(k>1))
 layer.paste(stone,(0,0),mask((slope[sub]-.14)*3.6))
 layer.paste(shore,(0,0),mask((2.2-h)*.65))
 road=mask(k==1)
 layer.paste(track,(0,0),road)
 # Fine gravel and soil flecks follow the coarse road spline and field survey.
 rng=np.random.default_rng(119+i)
 noise=rng.normal(0,11,(res,res)).astype('f')
 detail=Image.fromarray(np.clip(noise+128,0,255).astype('B'))
 layer=ImageChops.add(layer,detail.convert("RGB"),1,-128)
 if res==2048:
  # Fine worn road edges; isolated stones are local to travelled ground.
  draw=ImageDraw.Draw(layer)
  for u,v in rng.integers(3,res-4,(9000,2)):
   if road.getpixel((u,v))<120:continue
   r=int(rng.integers(1,4));c=tuple(int(q) for q in rng.uniform(.65,1.25)*np.array([149,131,110]))
   draw.ellipse((u-r,v-1,u+r,v+1),fill=c)
 # Static occlusion, projected from the same per-object footprint on both sides of a tile seam.
 light=Image.new('L',(400,400),255);draw=ImageDraw.Draw(light)
 for zz in range(max(z-1,0),min(z+2,20)):
  for xx in range(max(x-1,0),min(x+2,20)):
   for kind,east,north,base,w,d,a,height in objects[zz*20+xx]:
    u=(east+1000-x*100)*4;v=(north+1000-z*100)*4
    if u<-90 or v<-90 or u>490 or v>490:continue
    if kind==0:
     rad=w*3.35
     off=height*1.58;U=u+1.29*off;V=v+off
     draw.ellipse((U-rad,V-rad,U+rad,V+rad),fill=196)
     draw.line((u,v,U,V),fill=150,width=3)
    elif kind in (6,7,8,12):
     for f in (1,.7,.4,0):
      U=u+height*2.5*f;V=v+height*1.6*f
      draw.polygon([(U+4*(w*j*cos(a)-d*l*sin(a)),V+4*(w*j*sin(a)+d*l*cos(a))) for j,l in ((-1,-1),(-1,1),(1,1),(1,-1))],fill=int(146+51*f))
    elif kind in (2,5):draw.ellipse((u-w*5,v-d*5,u+w*5,v+d*5),fill=159)
 layer=ImageChops.multiply(layer,light.filter(ImageFilter.GaussianBlur(1.8)).resize((res,res)).convert("RGB"))
 buf=io.BytesIO();layer.save(buf,format="JPEG",quality=86 if res==2048 else 79,subsampling=2)
 return buf.getvalue()
def foliage(im):
 rgba=np.array(im.convert('RGBA'),float)
 rgb=rgba[:,:,:3]
 rgb[:]=np.clip(rgb*[1.13,1.37,1.08]+[19,26,20],0,255)
 rgba[:,:,3]=np.clip(rgba[:,:,3]*1.25,0,255)
 return Image.fromarray(rgba.astype('B'))
