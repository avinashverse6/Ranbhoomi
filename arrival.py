"""Original aerial ferry and scalloped silk canopy, built offline."""
from math import cos,sin,pi
import numpy as np

def build(Model):
 teal=[25,106,115]; copper=[223,147,64]; ivory=[240,214,148];red=[179,57,32]; dark=[49,40,42]
 def init():
  v.clear();rgb.clear();tri.clear()
 def add(p,c):
  v.append(p);rgb.append(c)
 def rings(rows,n,profile):
  base=len(v)
  for j,row in enumerate(rows):
   for i in range(n):
    t=i*2*pi/n;add(*profile(t,i,*row))
    if j:
     a=base+j*n+i;b=base+j*n+(i+1)%n
     tri.extend([[a-n,a,b],[a-n,b,b-n]])
 def hull(t,i,z,w,h,y,col):return [w*cos(t),y+h*sin(t),z],col
 def dome(t,i,y,w,d,col):return [w*cos(t),y,d*sin(t)],col
 def cable(a,b,r,c):
  axis=np.subtract(b,a);x=np.cross(axis,[0,0,1] if abs(axis[2])<.9*np.linalg.norm(axis) else [0,1,0])
  x=x*r/np.linalg.norm(x);z=np.cross(axis,x)/np.linalg.norm(axis)
  rings([(np.array(a),),(np.array(b),)],5,lambda t,i,q:(q+x*cos(t)+z*sin(t),c))
 def save(name):
  m=Model();m.mesh(v,rgb,tri);m.save(name)
 v=[];rgb=[];tri=[]
 # Twilight ferry. Six swept, ribbed textile bays and a raised glass clerestory
 # over a tapered timber keel. All silhouettes are original to this scene.
 shell=Model()
 def flush(tex):
  xyz=np.array(v)
  faces=np.array(tri).reshape(-1,3)
  flat=xyz[faces]
  normals=np.abs(np.cross(flat[:,1]-flat[:,0],flat[:,2]-flat[:,0]))
  # Planar projections per face with shared scans, no per-panel materials.
  ids=np.argmax(normals,axis=1)
  uv=np.stack([np.where(ids[:,None]==0,flat[:,:,2],flat[:,:,0]),np.where(ids[:,None]==1,flat[:,:,2],flat[:,:,1])],2)
  shell.mesh(flat.reshape(-1,3),np.array(rgb)[faces].reshape(-1,3),None,uv.reshape(-1,2)*.54,tex)
  init()
 def quad(a,b,c,d,tone):
  start=len(v)
  for pt in [a,b,c,d]:add(pt,tone)
  tri.extend([[start,start+1,start+2],[start,start+2,start+3]])
 def pod(x,y,z,length,width,height):
  rings([(f*length+z,r*width,r*height,y+.2*f*f,col) for f,r,col in
   [(-1,.028,[218,166,97]),(-.67,.78,[192,141,103]),(-.34,1,[231,190,145]),(.43,.94,[215,178,137]),(.79,.65,[189,134,102]),(1,.065,[162,108,76])]],20,
    lambda t,i,z,w,h,y,col:([x+w*cos(t),y+h*sin(t),z],col))
 pod(0,0,0,5.75,1.48,1.04)
 for side in (-1,1):
  pod(side*3.35,.38,1.35,3.55,.46,.48)
  for k in range(3):
   t=k*.24
   quad((side*.9,.28,1+t),(side*3.46,.66,2+t),(side*3.4,.4,2.28+t),(side*.9,.04,1.42+t),[178,130,91])
 flush('wood_table_001.jpg')
 def sail(side,bay,u,t):
  r=(bay+u)/3
  x=side*(1+5.9*r)
  y=.45+1.36*r*r+.29*sin(pi*u)*sin(pi*t)+.37*sin(pi*t)
  z=-3.65+r*3.85+(6.8-4.7*r)*t+.65*r*t
  return x,y,z
 for side in (-1,1):
  for bay in range(3):
   for j in range(10):
    for k in range(10):
     color=[214,175,111] if j in (0,9) or k in (0,8) else [42,95,110] if (j+k)%9 else [73,122,125]
     quad(*[sail(side,bay,(j+u)/10,(k+t)/10) for u,t in [(0,0),(1,0),(1,1),(0,1)]],color)
  for j in range(6):
   q=j/6
   def fin(u,v):
    return side*(3.32+.47*v),.63+v*(2.18-.37*u),2.25+u*2.58+v*(1.48-u*1.27)
   quad(fin(q,0),fin(q+1/6,0),fin(q+1/6,1),fin(q,1),[174,87,48] if j not in (0,5) else [244,201,125])
 # Layered swept feather bays with scalloped tips beyond the original wing.
 for side in (-1,1):
  for index in range(6):
   u=index/6
   def plume(s,t):
    q=u+s/6
    base=sail(side,2,1,q)
    length=1.26+1.24*sin(pi*(.11+.89*u))
    return (base[0]+side*t*length*(1-.08*abs(2*s-1)),
            base[1]+t*(1.54-1.05*u)+.16*sin(t*pi),
            base[2]+t*(.9+1.64*u)-.37*t*t)
   for j in range(4):
    for k in range(4):
     quad(*[plume((j+a)/4,(k+b)/4) for a,b in ((0,0),(1,0),(1,1),(0,1))],
          [215,165,92] if k==3 or j==0 else [39+index*5,92,103])
 flush('fabric_pattern_07_col_1.jpg')
 metal=[244,195,119];edge=[166,108,64]
 for side in (-1,1):
  for bay in range(3):
   for u in [0,1] if bay==2 else [0]:
    for t in np.arange(0,1,.2):cable(sail(side,bay,u,t),sail(side,bay,u,t+.2),.056,metal)
   for t in (0,1):cable(sail(side,bay,0,t),sail(side,bay,1,t),.059,metal)
  for z in (-.1,1.9,3.65):
   for j in range(12):
    def collar(a):
     return side*3.35+.48*cos(a),.41+.5*sin(a),z
    cable(collar(j*pi/6),collar((j+1)*pi/6),.045,metal)
  for j in range(9):
   q=-2.8+j*.7
   cable([side*1.3,.75,q],[side*.94,1.7,q*.86],.064,metal)
   cable([side*1.31,.72,q],[side*1.26,.72,q+.68],.057,edge)
 rings([(.71,1.39,3.88,metal),(.87,1.39,3.88,edge),(.92,1.26,3.54,metal)],32,dome)
 rings([(1.59,1.23,3.29,edge),(1.7,1.3,3.38,metal),(1.83,1.17,3.14,edge),(2.09,.6,2.04,metal),(2.13,.08,1.88,edge)],32,dome)
 for z in (-2.3,0,2.3):
  cable([0,1.93,z],[0,2.47,z],.065,metal)
 # A fluted roof crown, brass lantern caps and rising split tail arc.
 rings([(2.02,.74,.74,edge),(2.28,.83,.83,metal),(2.49,.71,.71,edge),(2.84,.35,.35,metal),(3.12,.065,.065,edge)],24,
  lambda t,i,y,w,d,color:([cos(t)*w*(1+.08*(i%2)),y,sin(t)*d*(1+.08*(i%2))],color))
 for side in (-1,1):
  def arc(t):return [side*(.16+1.28*sin(t*pi*.72)),.46+2.94*t*t,4.51+2.35*t]
  for i in range(10):cable(arc(i/10),arc((i+1)/10),.155-.086*i/10,metal)
 flush('brass_pot_01.jpg')
 rings([(.85,1.26,3.51,[18,38,48]),(1.39,1.15,3.29,[70,110,125]),(1.65,1.07,3.13,[32,63,76])],32,dome)
 shell.mesh(v,rgb,tri);shell.save('Pushpak');init()
 for j in range(14):
  base=len(v)
  for k in range(7):
   a=.08+k*.24
   for p in range(5):
    t=(j+p/4)*2*pi/14
    r=sin(a)*(1+.055*sin(p*pi/4))
    add([2.85*r*cos(t),4.65+1.32*cos(a)+.11*sin(p*pi/4),2.13*r*sin(t)],ivory if k in (1,6) else teal if j%2 else red)
    i=len(v)-1
    if k*p:tri.extend([[i-6,i-1,i],[i-6,i,i-5]])
  cable(v[base+30],[.2*(1 if cos(j*2*pi/14)>0 else -1),1.34,0],.012,ivory)
 save('Silk')
