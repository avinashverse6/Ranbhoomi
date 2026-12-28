"""Dyers Lane. Offline mesh authoring, metres in the survey frame."""
import math,struct,district
import numpy as np
from collections import defaultdict
stone='sandstone_blocks_05.jpg'
sill='red_sandstone_wall.jpg'
lime='plastered_wall_03_Diffuse.jpg'
wood='wood_shutter.jpg'
tile='clay_roof_tiles_02.jpg'

def chosen(o):
 return o[0]==6 and abs(o[1]+350)<55 and abs(o[2]+186)<56

def strip(faces,i,homes):
 X,Z=i%20*100-950,i//20*100-950
 keep=np.ones(len(faces),bool)
 for _,x,z,y,w,d,a,h in homes:
  if abs(x-X)>63 or abs(z-Z)>63:continue
  p=faces['xyz']*.01+[X-x,Z-z,-y]
  u,v,t=p.transpose(2,0,1);c,s=math.cos(a),math.sin(a)
  inside=(abs(u*c+v*s).max(1)<w+1.5)&(abs(v*c-u*s).max(1)<d+1.5)
  keep &= ~(inside & np.isin(faces['color'][:,3],[85,96,115,170,201]))
 return faces[keep]

def build(objects,ground,path):
 blocks=[defaultdict(lambda:([],[],[])) for _ in objects]
 homes=[]
 with path.open('ab') as out:
  for i,cell in enumerate(objects):
   for o in cell:
    if chosen(o):
     house(o,blocks[i],len(homes),ground,out)
     homes.append(o)
 print('Dyers Lane',len(homes),'homes',sum(district.gallery(o) for o in homes),'lofts',sum(len(v)//3 for b in blocks for v,_,_ in b.values()),'triangles')
 return blocks,homes

def house(o,block,index,ground,out):
 _,x,z,y,w,d,a,h=o
 c,s=math.cos(a),math.sin(a)
 loft=district.gallery(o)
 top=6.66 if loft else 3.51
 tint=[(249,236,210),(202,217,214),(249,210,175),(236,234,217)][index%4]
 stain=[(153,188,180),(200,172,140),(139,161,183)][index%3]
 def point(u,b,v):return (x+c*u-s*v,y+b,-z-s*u-c*v)
 def face(mat,P,shade=1.,color=(255,250,240),uv=None):
  vs,cs,ts=block[mat]
  pts=np.array(P)
  n=np.cross(pts[1]-pts[0],pts[2]-pts[0])
  if uv is None:
   axis=abs(n).argmax()
   uv=pts[:,[2 if axis==0 else 0,2 if axis==1 else 1]]*[1,-1]/(1.58 if mat==wood else 2.36)
  for j in (0,1,2,0,2,3) if len(P)==4 else (0,1,2):
   u,b,v=P[j]
   ao=1-.21*max(0,1-abs(b-.31))-.26*max(0,1-abs(b-top))*(mat!=tile)
   vs.append(point(u,b,v));cs.append(np.multiply(color,shade*ao));ts.append(uv[j])
 def box(mat,l,r,b,t,f,g,shade=1.,color=(255,250,240)):
  l,r=sorted((l,r));f,g=sorted((f,g))
  p=[(u,Y,v) for Y in (b,t) for v in (f,g) for u in (l,r)]
  for ids,k in [((0,2,3,1),.64),((4,5,7,6),1),((0,1,5,4),.99),((3,2,6,7),.93),((2,0,4,6),.95),((1,3,7,5),.98)]:
   face(mat,[p[j] for j in ids],shade*k,color)
 box(stone,-w-.07,w+.07,-1.25,.29,-d-.07,d+.07)
 box(sill,-w,w,.29,.31,-d,d,.97)
 for side in (-1,1):
  def front(mat,l,r,b,t,p,q,*args):box(mat,l,r,b,t,side*(d+p),side*(d+q),*args)
  for floor in range(1+loft):
   base=.31+3.2*floor
   B=base+1.07;T=base+2.39
   windows=[(-w*.57-.74,-w*.57+.74),(-.79,.79),(w*.57-.74,w*.57+.74)]
   for L,R in zip([-w]+[r for l,r in windows], [l for l,r in windows]+[w]):
    front(lime,L,R,base,T,-.16,.12,1,tint)
    front(stone,L,R,base,base+.41,-.17,.15,.94)
   front(lime,-w,w,T,base+3.2,-.16,.12,.91,tint)
   for j,(L,R) in enumerate(windows):
    door=j==1 and floor==0
    bot=base if door else B
    if not door:
     front(lime,L,R,base,B,-.16,.12,.95,tint)
     front(stone,L,R,base,base+.41,-.17,.15,.94)
     front(sill,L-.12,R+.12,B-.1,B,-.23,.32)
    for u in (L,R):front(wood,u-.045,u+.045,bot,T,-.19,.16,.83)
    front(wood,L-.17,R+.17,T-.06,T+.12,-.19,.24)
    if j!=1:
     for u in (L+.49,R-.49):front(wood,u-.023,u+.023,B,T,-.02,.04,.74)
     front(wood,L,R,B+.9,B+.96,-.03,.06,.81)
     for u,sg in [(L,-1),(R,1)]:
      end=u+sg*.63
      front(wood,u,end,B+.05,T-.08,.17,.24,1,stain)
      for Y in (B+.19,T-.28):front(wood,u,end,Y,Y+.085,.24,.28,.78)
    if door:
     front(wood,-1.23,1.23,T+.15,T+.23,-.1,.93)
     for u in (-.99,.99):front(wood,u-.06,u+.06,T-.16,T+.15,.12,.81,.82)
   # End elevations, recessed side lights
   for l,r in [(-d+.16,-.76),(.76,d-.16)]:
    box(lime,side*(w-.16),side*(w+.12),base,base+3.2,l,r,1,tint)
   for b,t in [(base,B),(T,base+3.2)]:box(lime,side*(w-.16),side*(w+.12),b,t,-.76,.76,.98,tint)
   for b in (B,T):box(wood,side*(w-.2),side*(w+.25),b-.08,b+.04,-.89,.89)
   for v in (-.71,-.36,0,.36,.71):box(wood,side*(w-.05),side*(w+.05),B,T,v-.03,v+.03)
   if floor:
    front(wood,-w,w,base-.13,base+.05,.12,.24)
  for u in (-w,w):
   front(stone,u-.15,u+.15,.31,top,-.2,.19)
   for j in range(3):
    X,_,Z=point(u*.86+j*.32,0,side*(d+.51+j*.09))
    Y=ground[round((1000-Z)/4),round((X+1000)/4)]
    out.write(struct.pack('<B5f',12+j%2,X,Y-.04,-Z,a+j,.78+j*.15))
  front(wood,-w-.49,w+.49,top-.17,top+.06,.08,.64,.85)
  for u in np.arange(-w,w,.81):front(wood,u,u+.11,top-.26,top-.14,-.36,.56,.9)
 # Sloping tiled hips, timber soffits and fired clay ridge courses
 W,D=w+.66,d+.68
 R=W-D*(.41,.93,.68)[index%3]
 H=top+D*(.36,.49,.43)[index%3]
 for sign in (-1,1):
  p=[(-W,top,sign*D),(W,top,sign*D),(R,H,0),(-R,H,0)]
  q=[(sign*W,top,-D),(sign*W,top,D),(sign*R,H,0)]
  for poly,axis in [(p,0),(q,2)]:
   if (axis==0 and sign==1) or (axis==2 and sign==-1):poly.reverse()
   face(tile,poly,1,(255,247,233),[(v[axis]/2.1,(H-v[1])/(H-top)*D/2.1) for v in poly])
   face(wood,[(u,b-.075,v) for u,b,v in reversed(poly)],.72)
  for other in (-1,1):
   face(sill,[(u+delta,b+.04,v) for u,b,v,delta in [(other*W,top,sign*D,-.12),(other*W,top,sign*D,.12),(other*R,H,0,.12),(other*R,H,0,-.12)]])
 box(sill,-R-.11,R+.11,H-.05,H+.14,-.14,.14)
 box(wood,-w,w,top-.09,top,-d,d,.78)
