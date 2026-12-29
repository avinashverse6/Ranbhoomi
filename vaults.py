"""Original scalloped sandstone vaults fitted to the survey's existing three passages."""
from math import cos,sin,pi
import numpy as np

def build(cells):
 for index,angle in enumerate((55,255,325)):
  az=angle*pi/180;c,s=cos(az),sin(az)
  pts=[];colors=[];coords=[]
  def point(u,v,h):
   return (-543+(64+u)*c-v*s,78+h,-421-(64+u)*s-v*c)
  def panel(a,b,d,e,shade,tint):
   for p in (a,b,d,a,d,e):
    u,v,h=p
    assert h>5
    pts.append(point(*p))
    colors.append(np.clip(np.multiply(shade,tint),0,255))
    coords.append(((v+.7*u)*.44,(h-.35*u)*.44))
  lobes=(7,9,5)[index]
  sectors=lobes*6
  for j in range(sectors):
   def arch(i):
    a=pi*i/sectors
    return 6.16*cos(a),5.51+3.33*sin(a)+.29*abs(sin(a*lobes))
   x,h=arch(j);y,k=arch(j+1)
   warm=(235,206,184)
   panel((-2.55,x,h),(-2.55,y,k),(2.55,y,k),(2.55,x,h),.57,warm)
   for side in (-1,1):
    u=2.55*side
    panel((u,x,h),(u,y,k),(u,y,9.85),(u,x,9.85),.88,warm)
    # Inlaid borders with two raised steps and a recessed soffit.
    for q,(width,base,tint) in enumerate(((.11,.0,(151,116,93)),(.33,.11,(255,239,197)),(.12,.44,(188,113,72)))):
     v=u+side*(.045 if q!=1 else .14)
     shade=.97-.12*(j%3==0)
     panel((v,x,h+base),(v,y,k+base),(v,y,k+base+width),(v,x,h+base+width),shade,tint)
     for lift in (base,base+width):
      panel((u,x,h+lift),(u,y,k+lift),(v,y,k+lift),(v,x,h+lift),.62,tint)
  X,H,Z=point(0,0,0)
  cell=int((X+1000)//100)+20*int((1000-Z)//100)
  cells[cell].append((np.asarray(pts),np.asarray(colors),np.asarray(coords),'sandstone_blocks_05.jpg'))
  print('Vault',angle,cell,len(pts)//3)
