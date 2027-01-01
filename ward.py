"""Nine settlements. Offline mesh authoring, metres in the survey frame."""
import math,district,yards
import numpy as np
from collections import defaultdict
stone='sandstone_blocks_05.jpg'
sill='red_sandstone_wall.jpg'
lime='plastered_wall_03_Diffuse.jpg'
wood='wood_shutter.jpg'
tile='clay_roof_tiles_02.jpg'

def region(o):
 if o[0]!=6:return -1
 x,z=o[1:3]
 for n,(X,Z,r) in enumerate([(-350,-186,100),(425,196,80),(352,-500,65),(-468,-605,60),(-543,421,55),(-339,683,60),(648,-127,60),(371,653,60),(-780,7,60)]):
  if abs(x-X)<r and abs(z-Z)<r:return n
 return -1

def chosen(o):return region(o)>=0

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
 homes=[];original=0;counts=[0]*9
 with path.open('ab') as out:
  for i,cell in enumerate(objects):
   for o in cell:
    if chosen(o):
     area=region(o)
     index=counts[area]+13
     if area==0 and abs(o[1]+350)<55 and abs(o[2]+186)<56:
      index=original;original+=1
     house(o,blocks[i],index,ground,out)
     counts[area]+=1
     homes.append(o)
 assert counts==[23,16,15,11,4,8,7,8,7],counts
 print('Wards',counts,len(homes),'homes',sum(district.gallery(o) for o in homes),'lofts',sum(len(v)//3 for b in blocks for v,_,_ in b.values()),'triangles')
 return blocks,homes

def house(o,block,index,ground,out):
 _,x,z,y,w,d,a,h=o
 c,s=math.cos(a),math.sin(a)
 loft=district.gallery(o)
 top=6.66 if loft else 3.51
 tint=[(249,236,210),(202,217,214),(249,210,175),(236,234,217)][index%4]
 stain=[(153,188,180),(200,172,140),(139,161,183)][index%3]
 area=region(o)
 if area==1:
  tint=[(230,234,209),(248,239,216),(215,225,205)][index%3]
  stain=(119,162,149)
 if area==2:
  tint=[(247,215,180),(234,191,151),(254,231,210)][index%3]
  stain=(174,132,112)
 if area==3:
  tint=[(215,205,184),(240,226,200)][index%2]
  stain=(129,155,163)
 if area in (4,6):
  tint=(221,199,173) if area==4 else (242,221,185)
  stain=(134,106,91)
 if area==5:
  tint=(213,229,217);stain=(100,153,162)
 if area>=7:
  tint=(217,210,198);stain=(162,130,101)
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
 box(stone,-w-.07,w+.07,-3.4 if area>=7 else -1.25,.29,-d-.07,d+.07)
 box(sill,-w,w,.29,.31,-d,d,.97)
 # Woven border and runner, clear of the stair cutout.
 for j,(width,length,dye) in enumerate([(1.12,1.68,stain),(1.03,1.59,(222,193,143)),(.98,1.54,stain)]):
  level=.32+j*.003
  face('fabric_pattern_07_col_1.jpg',[(u,level,v) for u,v in [(-width,-length),(width,-length),(width,length),(-width,length)]],1,dye)
 for side in (-1,1):
  # Taper both shoulders of the threshold into the sampled landscape.
  def ramp(u,t):
   v=side*(d+.15+t*1.4)
   X,_,Z=point(u,0,v)
   i,j=(1000+X)/4,(1000-Z)/4
   I,J=int(i),int(j)
   dx,dz=i-I,j-J
   a,b=ground[J,I:I+2];e,f=ground[J+1,I:I+2]
   floor=(a+(b-a)*dx+(e-a)*dz if dx+dz<=1 else f+(e-f)*(1-dx)+(b-f)*(1-dz))-y
   strength=(1-t)*min(1,(1.57-abs(u))/.65)
   return (u,floor+strength*(.31-floor)+.006,v)
  for L,R in [(-1.57,-.92),(-.92,.92),(.92,1.57)]:
   for j in range(4):
    q=[ramp(L,j/4),ramp(R,j/4),ramp(R,(j+1)/4),ramp(L,(j+1)/4)]
    face(stone,q if side>0 else q[::-1])
  frontEdge=side*(d+.15)
  face(sill,[(-.92,.31,side*d),(.92,.31,side*d),(.92,.316,frontEdge),(-.92,.316,frontEdge)])
  def front(mat,l,r,b,t,p,q,*args):box(mat,l,r,b,t,side*(d+p),side*(d+q),*args)
  for floor in range(1+loft):
   base=.31+3.2*floor
   B=base+1.07;T=base+2.39
   windows=[(-w*.57-.74,-w*.57+.74),(-.815,.815),(w*.57-.74,w*.57+.74)]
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
   if area==0 and floor==0:
    # Dyed fabric on the ground-floor shop windows. Hang clear of the
    # central door and the loft. Reuse the existing matte plaster grain.
    for wing in (-1,1):
     if wing==1 and index%3==2:continue
     mid=wing*.57*w
     dye=[(59,106,166),(45,117,137),(76,95,153)][(index+wing)%3]
     for u in (mid-1.05,mid+1.05):
      front(wood,u-.033,u+.033,T+.13,T+.2,.14,1.26,.78)
     def edge(i,depth,hem=0):
      t=i/8
      fold=.024*math.cos(i*math.pi)
      sag=.115*4*t*(1-t)
      return (mid+2.10*(t-.5),T+.53-depth*.31+fold-sag-hem,side*(d+.14+depth*1.1))
     for i in range(8):
      for start,end,shade,colour in [
        ((0,0),(1,0),1,dye),((1,0),(1,.115),.88,dye),
        ((1,.115),(1,.145),.94,(225,191,128))]:
       pts=[edge(i,*start),edge(i+1,*start),edge(i+1,*end),edge(i,*end)]
       # Explicit UVs keep the small hem independent of wall projection.
       uv=[(i/6,0),((i+1)/6,0),((i+1)/6,.6 if start[0]==0 else .06),(i/6,.6 if start[0]==0 else .06)]
       if side>0:pts.reverse();uv.reverse()
       face(lime,pts,shade*(.91 if i%2 else 1),colour,uv)
   if area in (1,5) and floor==0:
    # Orchard shade roof on cantilevered beams, entirely above the passage.
    for u in (-w+.16,-1.3,1.3,w-.16):
     front(wood,u-.068,u+.068,T+.04,T+.19,.1,1.24,.84)
    for offset,mat in ((.055,tile),(0,wood)):
     pts=[(u,T+b+offset,side*(d+v)) for u,b,v in
          [(-w-.22,.52,.11),(w+.22,.52,.11),(w+.22,.17,1.34),(-w-.22,.17,1.34)]]
     face(mat,pts if side>0 else pts[::-1],1 if mat==tile else .8)
    front(wood,-w-.22,w+.22,T+.08,T+.2,1.31,1.36)
   if area in (3,7,8):
    # Mill loft framing around, never through, the openings.
    for u in (-w+.25,-w*.31,w*.31,w-.25):
     front(wood,u-.075,u+.075,base,base+3.2,.14,.245,.79)
    front(wood,-w,w,base+.41,base+.53,.13,.25,.8)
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
  yards.plants(out,point,a,w,d,side,ground,index)
  front(wood,-w-.49,w+.49,top-.17,top+.06,.08,.64,.85)
  for u in np.arange(-w,w,.81):front(wood,u,u+.11,top-.26,top-.14,-.36,.56,.9)
 # Ox Road has stepped lime terraces with a recessed central roof monitor.
 # Keep the loft ceiling at the surveyed height. No extra walkable floor.
 if area in (2,4,6) and (loft or index%2==0):
  box(wood,-w,w,top-.09,top,-d,d,.78)
  box(sill,-w-.63,w+.63,top,top+.21,-d-.63,d+.63)
  for sign in (-1,1):
   for mat,a0,a1,lip in [(lime,.21,.72,.14),(stone,.72,.81,.22)]:
    box(mat,-w-.2,w+.2,top+a0,top+a1,sign*(d-lip),sign*(d+lip))
    box(mat,sign*(w-lip),sign*(w+lip),top+a0,top+a1,-d,d)
  if loft:
   box(lime,-2.8,1.7,top+.21,top+1.26,-1.6,1.6,1,tint)
   for sign in (-1,1):
    box(wood,-2.45,1.35,top+.54,top+1.08,sign*1.61,sign*1.68,.55)
    for u in np.linspace(-2.36,1.28,12):
     box(wood,u,u+.07,top+.54,top+1.08,sign*1.68,sign*1.72)
   box(stone,-3.06,1.96,top+1.26,top+1.44,-1.85,1.85)
  return
 # Sloping tiled hips, timber soffits and fired clay ridge courses
 W,D=w+.66,d+.68
 gable=area in (3,7) or index%3==0
 R=W if gable else W-D*(.41,.93,.68)[index%3]
 H=top+D*(.61 if area in (3,7,8) else (.36,.49,.43)[index%3])
 for sign in (-1,1):
  p=[(-W,top,sign*D),(W,top,sign*D),(R,H,0),(-R,H,0)]
  q=[(sign*W,top,-D),(sign*W,top,D),(sign*R,H,0)]
  if gable:
   # Closed plaster verge inside the tile overhang and slatted attic vent.
   end=sign*(w+.12)
   face(lime,[(end,top,-D),(end,top,D),(end,H,0)],.93,tint)
   for v in (-.4,-.2,0,.2,.4):
    box(wood,end,end+.08*sign,top+.2,top+.79-abs(v)*.35,v-.065,v+.065,.48)
   for slope in (-1,1):
    face(wood,[(sign*W,top-.13,slope*D),(sign*W,top,slope*D),(sign*W,H,0),(sign*W,H-.13,0)],.88)
  for poly,axis in ([(p,0)] if gable else [(p,0),(q,2)]):
   if (axis==0 and sign==1) or (axis==2 and sign==-1):poly.reverse()
   face(tile,poly,1,(255,247,233),[(v[axis]/2.1,(H-v[1])/(H-top)*D/2.1) for v in poly])
   face(wood,[(u,b-.075,v) for u,b,v in reversed(poly)],.72)
  for other in (-1,1):
   face(sill,[(u+delta,b+.04,v) for u,b,v,delta in [(other*W,top,sign*D,-.12),(other*W,top,sign*D,.12),(other*R,H,0,.12),(other*R,H,0,-.12)]])
 box(sill,-R-.11,R+.11,H-.05,H+.14,-.14,.14)
 if loft:
  # A covered ridge vent breaks up the longer rooflines over workshops.
  L=min(1.8,R-.12)
  box(wood,-L,L,H-.38,H+.44,-.41,.41,.49)
  for side in (-1,1):
   for u in np.linspace(-L,L,8):
    box(wood,u-.045,u+.045,H-.13,H+.48,side*.41,side*.49)
   face(tile,[(-L-.2,H+.37,side*.75),(L+.2,H+.37,side*.75),(L+.2,H+.78,0),(-L-.2,H+.78,0)])
   face(lime,[(side*L,H+.39,-.75),(side*L,H+.39,.75),(side*L,H+.78,0)],.84,tint)
  box(sill,-L-.25,L+.25,H+.72,H+.88,-.1,.1)
 box(wood,-w,w,top-.09,top,-d,d,.78)


def terraces(grid,objects):
 # Local grading at Watch only. Use the rendered 4 m triangular grid for
 # both the survey bytes and ground mesh, before any derived normals.
 z,x=np.mgrid[-1000:1001:4,-1000:1001:4]
 for o in (o for cell in objects for o in cell if region(o)==8):
  _,X,Z,Y,w,d,a,h=o
  if round(X) not in (-796,-802,-815):continue
  u=abs((x-X)*math.cos(a)+(z-Z)*math.sin(a))
  v=abs((z-Z)*math.cos(a)-(x-X)*math.sin(a))
  edge=np.maximum(u-w,v-d)
  weight=yards.sat((6.5-edge)/5)
  grid['height'][:]=np.rint(grid['height']*(1-weight)+100*Y*weight)
