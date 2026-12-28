"""World-space wear, sill shade and apron planting for the survey district."""
import numpy as np
from math import sin,cos
from PIL import Image
import struct

def sat(x):
 a=np.clip(x,0,1)
 return a*a*(3-2*a)

def bake(x,z,road,silt,light,homes,furn):
 X,Z=100*x-1000,100*z-1000
 local=[o for o in homes if abs(o[1]-X-50)<76 and abs(o[2]-Z-50)<76]
 if not local and not (200<X<600 and -100<Z<400 or -700<X<-200 and -900<Z<-400 or 100<X<500 and -700<Z<-200):return road,silt,light
 n=road.width
 R,S,L=[np.array(im,dtype=np.float32) for im in (road,silt,light)]
 # Texture centres, independent of tile resolution. Warp the dirt edge only.
 grid=(np.arange(n,dtype='f')+.5)*(100/n)
 U=X+grid[None,:];V=Z+grid[:,None]
 noise=np.sin(U*2.4+V*.7)*np.cos(V*3.3)+.5*np.sin(V*7-U*4)+.38*np.cos(U*10+V*6)
 # Gravel fans at the quarry, green margins in Fishers, dry banks at Watch.
 for cx,cz,r,amount in [(648,-127,79,172),(-339,683,72,80),(-780,7,81,128),(371,653,65,112),(-543,421,56,106)]:
  if abs(cx-X-50)>r+55 or abs(cz-Z-50)>r+55:continue
  patch=sat(.38+.25*np.sin(.19*U+.13*V)+.26*np.cos(.27*V+.06*U)+.16*noise)
  S=np.maximum(S,amount*patch*sat((r-np.hypot(U-cx,V-cz))/22))
 fields(U,V,S,L,noise)
 shade=np.zeros_like(L)
 for _,cx,cz,y,w,d,a,h in local:
  u=(U-cx)*cos(a)+(V-cz)*sin(a)
  v=(V-cz)*cos(a)-(U-cx)*sin(a)
  side=np.abs(u)-w;front=np.abs(v)-d
  wall=np.hypot(np.maximum(side,0),np.maximum(front,0))
  # Earth worn against the plinth, wider beneath the eaves and market stalls.
  skirt=sat((1.75+.21*noise-wall)/1.3)
  yard=sat((3.6+.34*noise-front)/1.9)*sat((1.1-side)/1.8)*sat(front+1)
  t=np.maximum(front,0)
  bend=.045*t*np.sin(.37*t+a)+.09*noise
  across=np.abs(u-bend)
  trail=sat((1.65+.32*np.cos(.56*t)+.19*noise-across)/1.05)*sat((16-t)/8)*sat(front+1)
  S=np.maximum(S,(176+noise*25)*np.maximum(skirt,yard))
  R=np.maximum(R,(222+17*noise)*np.maximum(.49*yard,trail))
  shade=np.maximum(shade, .43*sat((.94-wall)/.94))
 for kind,cx,cy,cz,a,scale in furn:
  if abs(cx-X-50)>52 or abs(cz-Z-50)>52:continue
  if not any(abs(cx-h[1])<10 and abs(cz-h[2])<10 for h in local):continue
  radius=min(1.12,.26+.31*scale)
  shade=np.maximum(shade,.58*sat(1-np.hypot(U-cx,V-cz)/radius))
 return tuple(Image.fromarray(np.clip(c,0,255).astype('B')) for c in (R,S,L*(1-shade)))

def plants(out,point,a,w,d,side,ground,index):
 # Reserve the doorway, loose goods and threshold shoulders. Match terrain triangles.
 rng=np.random.default_rng(617+index*11+side)
 for flank in (-1,1):
  for u,dist in [(w-.43,.64),(w+.68,1.34),(2.5+rng.uniform(0,.65),3.86)]:
   X,_,Z=point(u*flank,0,side*(d+dist))
   i,j=(1000+X)/4,(1000-Z)/4
   col,row=int(i),int(j)
   dx,dz=i-col,j-row
   A,B=ground[row,col:col+2];C,D=ground[row+1,col:col+2]
   y=A+(B-A)*dx+(C-A)*dz if dx+dz<=1 else D+(C-D)*(1-dx)+(B-D)*(1-dz)
   kind=12 if dist<1 else 13
   out.write(struct.pack('<B5f',kind,X,y-.023,-Z,a+rng.uniform(-2,2),rng.uniform(1.55,2.28)))

def meadow(x,z,y):
 # Low-frequency variation shared at cell boundaries on the 4 m grid.
 bands=np.sin(.036*x+.025*z+1.3*np.sin(.052*z))
 scatter=np.sin(x*.147-z*.067)*np.cos(z*.12+.041*x)
 damp=sat((11-y)/10)
 straw=sat(.42+.32*bands+.22*scatter+.003*y-.36*damp)
 return np.stack((.89+.17*straw,.98-.08*straw+.02*scatter,1.04-.22*straw+.07*damp),1)

def fields(U,V,S,L,noise):
 # Follow the agricultural edges around three settlements. Ground-level
 # relief is material only, so these lines never obstruct travel.
 for cx,cz,angle,width,depth,spacing in (
    (441,250,.33,103,59,2.1),(365,119,-.25,79,46,2.7),
    (-453,-658,-.18,91,47,2.4),(308,-454,.54,65,38,3.2)):
  if abs(U[0,U.shape[1]//2]-cx)>185 or abs(V[V.shape[0]//2,0]-cz)>185:continue
  u=(U-cx)*cos(angle)+(V-cz)*sin(angle)
  v=(V-cz)*cos(angle)-(U-cx)*sin(angle)+2.3*np.sin(.057*u)
  edge=np.maximum(abs(u)-width,abs(v)-depth)
  blend=sat((-edge+noise*.6)/5)
  rows=sat(.53+.45*np.cos(v*(6.283185/spacing))+.13*noise)
  lane=sat(1.1-abs(u+width*.18+.7*np.sin(v*.09))*.65)
  S[:]=np.maximum(S,blend*(32+85*rows+95*lane))
  L*=1-blend*(.04+.082*rows)
