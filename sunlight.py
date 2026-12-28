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
  # Latitude strip, horizon to zenith, wrapped by the game sky mesh.
  lat=np.linspace(0,np.pi/2,512)
  scan=hdr[((.5-lat/np.pi)*h).astype(int).clip(0,h//2-6)]
  cloud=scan/(scan+.62)*[.91,1.08,1.27]
  haze=np.exp(-lat*5.2)[:,None,None]
  rgb=np.clip(cloud*(1-haze)+haze*np.array([.76,.82,.86]),0,1)
  Image.fromarray((rgb*255).astype('B')).resize((2048,512)).save('assets/horizon.jpg',quality=93)
def paint(grid,ground,slope,i,objects,cast):
 z,x=divmod(i,20);sub=np.s_[z*25:z*25+26,x*25:x*25+26]
 tile=grid[sub];h=ground[sub];k=tile['surface']
 res=512 if len(cast)>60 else 256
 def mask(a):
  im=Image.fromarray(np.uint8(np.clip(a*255.,0,255)))
  return im.resize((res,res),Image.Resampling.BICUBIC,box=(.5,.5,25.5,25.5))
 road=mask(k==1)
 # Fine variation breaks up pasture and feathered track boundaries.
 rng=np.random.default_rng(713+i)
 noise=sum((np.asarray(Image.fromarray(rng.normal(0,1,(n,n)).astype('f')).resize((res,res),Image.Resampling.BICUBIC))*gain for n,gain in [(10,13),(38,9),(120,6)]))
 fade=np.minimum(1,np.sin(np.linspace(0,np.pi,res))*6)
 noise*=fade[:,None]*fade[None,:]
 road=np.asarray(road,dtype='f')
 # Vary the surface within each lane. Retain exact edge weights at cell boundaries.
 shoulder=np.sin(road*.01232)
 rut=mask(k==1).filter(ImageFilter.GaussianBlur(res*.018))
 road=Image.fromarray(np.clip(road+noise*3*shoulder-(road/255)*np.clip(21+noise*1.8,0,80),0,255).astype('B'))
 silt=np.asarray(mask(k>1),dtype=float)
 silt=Image.fromarray(np.clip(silt+np.minimum(65,abs(noise)*2.4)*(np.asarray(rut)/255)+np.maximum(0,noise-8)*2,0,255).astype('B'))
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
 # Actual mesh silhouettes include canopies, projecting eaves and shaded doorways.
 for face in cast:draw.polygon(face,fill=132)
 # Feather contact shade into a wider penumbra, baked once.
 light=Image.blend(light.filter(ImageFilter.GaussianBlur(.72)),light.filter(ImageFilter.GaussianBlur(5)),.32)
 light=Image.fromarray(np.clip(np.asarray(light.resize((res,res)),dtype='f')*.96+noise*.72,0,255).astype('B'))
 buf=io.BytesIO();Image.merge('RGB',(road,silt,light)).save(buf,format='PNG')
 return buf.getvalue()
def foliage(im):
 rgba=np.array(im.convert('RGBA'),float)
 rgb=rgba[:,:,:3]
 rgb[:]=np.clip(rgb*[1.05,1.04,1.01]+[26,28,23],0,255)
 rgba[:,:,3]=np.clip(rgba[:,:,3]*1.25,0,255)
 return Image.fromarray(rgba.astype('B'))
