"""Local joinery and textile details. Dimensions follow the Dhara survey."""
from math import cos,sin,pi
from functools import lru_cache
from PIL import Image,ImageFilter
import io,numpy as np
def houses(mesh,items):
 for k,x,z,y,w,d,a,h in items:
  if k!=6:continue
  theme=abs(round(x*3+z*7))%4
  accent=[(88,127,132),(166,88,52),(194,156,102),(117,133,95)][theme]
  vs=[];uv=[];rgb=[]
  def panel(pts,tone,repeat=1):
   p=np.array(pts)
   u=np.linalg.norm(p[1]-p[0])*repeat
   v=np.linalg.norm(p[2]-p[1])*repeat
   for j in (0,1,2,0,2,3):
    vs.append(pts[j]);uv.append([(0,u,u,0)[j],(0,0,v,v)[j]]);rgb.append(tone)
  for side in (-1,1):
   def face(l,r,b,t,offset,col):
    Z=(d+offset)*side
    panel([(l,b,Z),(r,b,Z),(r,t,Z),(l,t,Z)],col)
   # Reveal panels sit clear of the central 1.52 metre passage.
   for s in (-1,1):
    face(.81*s,.98*s,.32,2.72,.14,accent)
    face(1.01*s,w*s,.34,.68,.111,accent)
    face(1.01*s,w*s,.69,.74,.115,[233,209,159])
    face((w-.2)*s,w*s,.32,3.48,.112,accent)
    face(1.01*s,w*s,.34,.56,-.121,[162,116,75])
   face(-w,w,2.83,2.98,.113,accent)
   # Shaped projecting cornice and angled corbels, all above openings.
   span=[1.47,w+.21,1.96,w*.8][theme]
   length=[.83,.65,1.14,.72][theme]
   A=side*(d+.06);B=side*(d+length)
   panel([(-span,3.38,A),(span,3.38,A),(span,3.03,B),(-span,3.03,B)],[206,159,117])
   face(-span,span,2.93,3.045,length,accent)
   face(-span,span,2.97,2.995,length+.005,[239,201,144])
   for q in np.linspace(-span+.12,span-.12,4 if span>2 else 2):
    panel([(q,2.72,A),(q,3.02,B),(q,3.12,B),(q,2.89,A)],[190,142,97])
   for u in np.linspace(-span+.1,span-.1,max(3,int(span*4))):
    face(u-.042,u+.042,2.858,2.965,length-.014,[185,145,104])
   if theme in (0,2):
    for t in np.linspace(0,pi,12)[:-1]:
     def arch(radius,angle):return (radius*cos(angle),2.68+radius*.44*sin(angle),side*(d+.145))
     panel([arch(.84,t),arch(1.02,t),arch(1.02,t+pi/11),arch(.84,t+pi/11)],accent)
   # Interior ceiling joists span across the clear door lane.
   for u in (-w*.68,0,w*.68):
    panel([(u-.085,3.31,0),(u+.085,3.31,0),(u+.085,3.31,side*d),(u-.085,3.31,side*d)],[151,112,78])
  def emit(tex):
   u,b,v=np.array(vs).T
   mesh.mesh(np.column_stack((x+u*cos(a)-v*sin(a),y+b,-z-u*sin(a)-v*cos(a))),rgb,None,uv,tex)
   vs.clear();rgb.clear();uv.clear()
  # Deep jambs, hinged side leaves and a layered lintel within the surveyed walls.
  upper=gallery((k,x,z,y,w,d,a,h))
  for side in (-1,1):
   front=side*(d+.17);inside=side*(d-.16)
   for hand in (-1,1):
    u=.80*hand
    panel([(u,.32,inside),(u,.32,front),(u,2.72,front),(u,2.72,inside)],[174,138,96])
    if hand==1 or theme==1:
     for col in range(4):
      l=hand*(.85+.163*col);r=l+hand*.157
      panel([(l,.36,front),(r,.36,front),(r,2.66,front),(l,2.66,front)],[204-12*col,152-8*col,111])
     for Y in (.52,1.42,2.45):
      face(.86*hand,1.49*hand,Y,Y+.086,.184,[100,95,79])
   for j in range(7):
    l=-.736+j*.21
    face(l,l+.088,2.73,2.94,.17,[240,197,118])
   # Small shades over the existing side window bays.
   for hand in (-1,1):
    c=hand*w*.57
    for storey in range(2 if upper else 1):
     Y=3.2*storey
     for top in (1.18,2.65):
      face(c-1.05,c+1.05,Y+top,Y+top+.076,.162,[183,141,109])
     if theme!=3:
      panel([(c-1.14,2.84+Y,front),(c+1.14,2.84+Y,front),(c+1.17,2.67+Y,front+.42*side),(c-1.17,2.67+Y,front+.42*side)],accent)
   # Recessed indoor wall panels have no protrusion into the stair corridor.
   for hand in (-1,1):
    face(hand*.84,hand*w,.38,.88,-.17,[169,137,109])
    face(hand*.84,hand*w,.87,.93,-.175,accent)
   if upper:
    face(-w,w,3.4,3.57,.168,[147,108,87])
    for j in range(-5,6):
     face(j*.147,j*.147+.038,4.60,5.87,.15,accent)
    for t in [4.63,5.25,5.83]:face(-.81,.81,t,t+.05,.16,[223,167,97])
  emit('wood_table_001.jpg')
  for side in (-1,1):
   for hand in (-1,1):
    for j in range(3):
     b=-.31+j*.21
     face(.81*hand,w*hand,b,b+.21,.14,[201,183,157] if j<2 else [234,211,169])
    for j in range(5):
     face(hand*(w-.36),hand*w,.34+.52*j,.81+.52*j,.16,[225,204,174])
  emit('sandstone_blocks_05.jpg')
  for i,(width,depth,col) in enumerate([(1.11,1.55,accent),(.995,1.44,[216,188,138]),(.95,1.39,accent)]):
   t=.325+.003*i
   panel([(-width,t,-depth),(width,t,-depth),(width,t,depth),(-width,t,depth)],col,1.8)
  emit('fabric_pattern_07_col_1.jpg')
@lru_cache(None)
def finish(key):
 source,tone,amount={
  'Field.Hide':('leather_red_02_coll1',[111,76,48],.58),
  'Field.Oak':('wood_table_001',[143,93,56],.64),
  'Field.Bronze':('brass_pot_01',[172,128,73],.32),
  'Field.Canvas':('fabric_pattern_07_col_1',[113,132,116],.66),
  'Field.Steel':('plastered_wall_03_Diffuse',[159,167,171],.24),
  'Field.Ash':('leather_red_02_coll1',[134,126,115],.42),
  'Field.Bay':('leather_red_02_coll1',[112,67,42],.18)
 }[key]
 im=Image.open('data/'+source+'.jpg').convert('L').resize((512,512))
 raw=np.asarray(im,dtype=float)
 fine=raw-np.asarray(im.filter(ImageFilter.GaussianBlur(6)))
 relief=np.clip(fine/max(fine.std(),2),-3,3)
 field=1+amount*(.16*relief+.12*(raw-raw.mean())/max(raw.std(),2))
 if key=='Field.Bay':
  rng=np.random.default_rng(461)
  field+=.075*np.array(Image.fromarray(rng.normal(size=(512,128)).astype('f')).resize((512,512)))
 out=io.BytesIO();Image.fromarray(np.clip(field[:,:,None]*tone,0,255).astype('B')).save(out,'PNG')
 return out.getvalue()

def gallery(o):
 k,x,z,y,w,d,a,h=o
 return k==6 and d>3.55 and w>5.8 and h<8

def raise_roofs(faces,ci,objects):
 # Survey geometry is stored in centimetres. Keep ground doors and
 # windows. Duplicate only the wall envelope and move roof, gables and eaves.
 if not len(faces):return faces
 xyz=faces['xyz']*.01+[ci%20*100-950,ci//20*100-950,0]
 center=xyz.mean(1)
 extras=[]
 for o in objects:
  if not gallery(o):continue
  k,x,z,y,w,d,a,h=o
  u=abs((center[:,0]-x)*cos(a)+(center[:,1]-z)*sin(a))
  v=abs((center[:,1]-z)*cos(a)-(center[:,0]-x)*sin(a))
  mask=(u<w+1)&(v<d+1)
  roof=mask&(xyz[:,:,2].min(1)>y+3.32)
  wall=mask&~roof&(center[:,2]>y+.47)&((abs(u-w)<.4)|(abs(v-d)<.4))
  add=faces[wall].copy();add['xyz'][:,:,2]+=320;extras.append(add)
  if roof.any():
   if not faces.flags.writeable:faces=faces.copy()
   faces['xyz'][roof,:,2]+=320
 return np.concatenate([faces]+extras) if extras else faces

def upstairs(mesh,items):
 for o in items:
  if not gallery(o):continue
  k,x,z,y,w,d,a,h=o
  v=[];uv=[];rgb=[]
  def quad(pts,c):
   W=np.linalg.norm(np.subtract(pts[1],pts[0]))
   D=np.linalg.norm(np.subtract(pts[2],pts[1]))
   for j in (0,1,2,0,2,3):
    v.append(pts[j]);uv.append([(0,W,W,0)[j]*.54,(0,0,D,D)[j]*.54]);rgb.append(c)
  def deck(l,r,b,t,Y,c):
   quad([(l,Y,b),(r,Y,b),(r,Y,t),(l,Y,t)],c)
  # Window bounce on the exposed flight. Floor and landing are the same timber.
  oak=[247,226,196];deep=[167,137,110]
  for l,r,b,t in [(-w,-3,-d,d),(-1.4,w,-d,d),(-3,-1.4,-d,-2),(-3,-1.4,2,d)]:
   deck(l,r,b,t,3.51,oak);deck(l,r,b,t,3.43,deep)
  for j in range(20):
   z0=-2+.2*j;Y=.31+.16*j
   daylight=.87+.13*abs(j-9.5)/9.5
   # Split the tread at its worn lip without adding a raised collision edge.
   deck(-3,-1.4,z0,z0+.043,Y+.16,[255,249,226])
   deck(-3,-1.4,z0+.043,z0+.2,Y+.16,np.multiply(oak,daylight))
   quad([(-3,Y,z0),(-1.4,Y,z0),(-1.4,Y+.16,z0),(-3,Y+.16,z0)],deep)
  for u in (-3,-1.4):
   quad([(u,.31,-2),(u,.31,2),(u,3.51,2),(u,.47,-2)],deep)
   for q in range(9):
    b=-2+.5*q;H=.44+q*.38
    quad([(u,H,b),(u,H,b+.055),(u,H+.88,b+.055),(u,H+.88,b)],oak)
   quad([(u,1.25,-2),(u,4.29,2),(u,4.38,2),(u,1.34,-2)],oak)
  for side in (-1,1):
   Z=side*d
   quad([(-.87,3.46,Z),(.87,3.46,Z),(.87,4.58,Z),(-.87,4.58,Z)],oak)
   for U in (-.61,-.31,0,.31,.61):
    quad([(U,4.58,Z),(U+.04,4.58,Z),(U+.04,5.91,Z),(U,5.91,Z)],deep)
  u,b,t=np.array(v).T
  mesh.mesh(np.column_stack((x+u*cos(a)-t*sin(a),y+b,-z-u*sin(a)-t*cos(a))),rgb,None,uv,'wood_shutter.jpg')
