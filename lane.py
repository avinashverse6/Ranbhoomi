"""Dyers Lane. Build shared static surfaces, projections and survey blockers together."""
import numpy as np,io,struct
from PIL import Image
from math import sin,cos
def build(Model,A,textures,objects,cast,ground):
 cells=[[] for _ in range(400)]
 art=np.load('cast/quarter.npz')
 for name in ['wall','trim','cab','stump']:
  buf=io.BytesIO()
  Image.open('cast/lane_'+name+'.webp').save(buf,'JPEG',quality=95)
  textures[name+'.jpg']=buf.getvalue()
 # Two shared meshes regardless of house count. Face the doors toward the aisle.
 center=(art['cab0'][:,:3].min(0)+art['cab0'][:,:3].max(0))*.5
 center[1]=0
 for name,key in [('prop15','cab0'),('prop16','low')]:
  shape=art[key]
  m=Model()
  m.mesh((shape[:,:3]-center)*[1,1,-1],[243,230,213],None,shape[:,3:],'cab.jpg')
  m.save(name)
  print(name,len(shape)//3)
 blocks=[]
 def block(x,z,y,w,d,a=0):
  blocks.append(struct.pack('<B6f',40,x,z,y,w,d,a))
 def place(key,x,z,y,a=0):
  parts=[k for k in art if k.startswith(key)]
  base=np.vstack([art[k][:,:3] for k in parts])
  cen=(base.min(0)+base.max(0))/2
  for k in parts:
   l,t,b=art[k][:,:3].T
   u,v=l-cen[0],b-cen[2]
   if key in ('gate','wall'):
    u,v=v,u
    if key=='wall':
     u=u*.32
     t=np.where(t<=7.03,t*.39,2.7417+(t-7.03)*.77)
    else:t=np.where(t<4.4,t,4.4+(t-4.4)*.62)
    tex=['wall','trim'][int(k[-1])]
   else:tex=key
   X=x+cos(a)*u-sin(a)*v;Z=z+sin(a)*u+cos(a)*v
   pts=np.stack((X,y+t,-Z),1)
   shade=np.clip(.69+.29*np.minimum(1,t*2.4),.52,1)[:,None]
   col=shade*([248,214,179] if tex=='wall' else [229,182,125] if tex=='trim' else [250,244,233])
   if tex=='wall':
    # World-space mineral wash and damp courses, without extra draw calls.
    weather=np.sin(1.8*X+.63*Z)+.42*np.cos(5*X-4*Z+1.3*t)
    damp=np.clip((1.27+.33*weather-t)*1.4,0,1)[:,None]
    col=col*(1+.065*weather[:,None])*(1-damp*[.31,.17,.19])
    col=np.minimum(255,col+[4,9,14])
   cells[int((x+1000)//100)+20*int((z+1000)//100)].append((pts,col,art[k][:,3:],tex+'.jpg'))
   if key=='cab':continue
   proj=np.stack([X+1000+.94*t,Z+1000-.56*t],1).reshape(-1,3,2)
   for i in range(int(proj[:,:,0].min()//100),int(proj[:,:,0].max()//100)+1):
    for j in range(int(proj[:,:,1].min()//100),int(proj[:,:,1].max()//100)+1):
     cast[j*20+i].extend(map(tuple,((proj-[100*i,100*j])*4).astype(int).reshape(-1,6)))
 # Two distinct piers with a continuous central lane. The lintel clears mounted travel.
 X,Z=-353.2,-196
 place('gate',X,Z,14.94)
 for side in (-1,1):
  block(X+side*2.69,Z,15,1.02,1.33)
  place('wall',X+side*6.05,Z,14.94)
  block(X+side*6.05,Z,15,2.38,1.28)
 # Indigo and madder trade colours folded over the outer piers.
 cloth=[];tints=[];uv=[]
 for side in (-1,1):
  for face in (-1,1):
   for j in range(10):
    for row in range(6):
     for du,dv in ((0,0),(1,0),(1,1),(0,0),(1,1),(0,1)):
      u=(j+du)/10;v=(row+dv)/6
      cloth.append((X+side*(2.07+1.15*u),20.46-v*(1.76-.29*abs(2*u-1)),
                    -Z-face*(1.363+.026*sin(18*u+v)+.035*v*v)))
      tint=[251,193,97] if j in (0,9) or row in (0,4) else [57,134,149] if side<0 else [191,73,47]
      tints.append(np.array(tint)*(.86+.14*cos(u*18+v)))
      uv.append((u,.5*v))
 # Banner tips must clear the mounted head envelope above the 14.94 m plinth.
 assert min(v[1] for v in cloth)-14.94>3.70
 cells[166].append((np.array(cloth),tints,uv,'fabric_pattern_07_col_1.jpg'))
 for x,z in [(-343,-191),(-338,-199),(-371,-180),(-332,-189),(-361,-165),(-378,-188)]:
  y=ground[round((z+1000)/4),round((x+1000)/4)]
  place('stump',x,z,y,abs(x)%6)
  block(x,z,y,.47,.45,abs(x)%6)
 for entries in objects:
  for k,x,z,y,w,d,a,h in entries:
   if k!=6 or abs(x+350)>55 or abs(z+186)>56:continue
   # Face inward from the left wall, away from the centre aisle and existing table.
   u,v=-w+.56,1.55
   X=x+u*cos(a)-v*sin(a);Z=z+u*sin(a)+v*cos(a)
   with (A/'placements').open('ab') as f:f.write(struct.pack('<B5f',15,X,y+.316,Z,1.5707963-a,1))
   block(X,Z,y+.316,.32,.60,a)
 with (A/'basin').open('ab') as f:f.writelines(blocks)
 print('Merchant quarter blockers',len(blocks),'triangles',sum(len(p)//3 for cell in cells for p,*_ in cell))
 return cells
