"""Original fictional costume props. Generated in skin-local coordinates."""
import numpy as np
from math import sin,cos,pi

def relic(item):
 rows=[];indices=[]
 brass=(.95,.68,.34);jade=(.16,.55,.51);slate=(.26,.31,.35);silver=(.83,.82,.71)
 def ribbon(a,b,c,d,color):
  base=len(rows)
  n=np.cross(np.subtract(b,a),np.subtract(d,a));n/=max(1e-9,np.linalg.norm(n))
  for pt in (a,b,c,d):rows.append([*pt,0,0,*color,1,*n,78,0,0,0,1,0,0,0])
  indices.extend([base,base+1,base+2,base,base+2,base+3])
 if item==9:
  # Enamel sun halo with alternating petal inlays.
  def pt(i,r,z):
   a=2*pi*i/48
   return (cos(a)*r,.197+sin(a)*r,z)
  profile=[(.168,-.013),(.168,.013),(.177,.017),(.207,.017),(.219,.008),(.219,-.008),(.207,-.017),(.177,-.017),(.168,-.013)]
  for i in range(48):
   for j,(a,b) in enumerate(zip(profile,profile[1:])):
    color=(brass if i%6==0 else jade) if j in (2,6) else silver if j in (3,4,5) else brass
    ribbon(pt(i,*a),pt(i+1,*a),pt(i+1,*b),pt(i,*b),color)
 else:
  # Fan crest with a nested gilded silhouette.
  for i in range(12):
   def ring(k,y,r):return (r*cos(pi*k/6),y,r*sin(pi*k/6))
   bands=[(-.135,.032),(-.095,.021),(.13,.024),(.16,.033),(.45,.024),(.64,.035),(.67,.001)]
   for (a,r),(b,s),col in zip(bands,bands[1:],(brass,slate,brass,jade,slate,brass)):
    ribbon(ring(i,a,r),ring(i,b,s),ring(i+1,b,s),ring(i+1,a,r),col)
  for i in range(16):
   def fan(k,t,z):
    a=k*pi/16
    return (.018+t*(.14+.093*sin(a)),.55+cos(a)*(.054+.125*t),z)
   for sign in (-1,1):
    for l,h,col in ((0,.28,brass),(.28,.68,jade if i%4 else brass),(.68,.76,brass),(.76,1,silver)):
     pts=[fan(k,t,.025*sign) for k,t in ((i,l),(i,h),(i+1,h),(i+1,l))]
     ribbon(*(pts if sign<0 else pts[::-1]),col)
   ribbon(fan(i,1,-.025),fan(i+1,1,-.025),fan(i+1,1,.025),fan(i,1,.025),slate)
 return np.asarray(rows,'<f'),np.asarray(indices,'<I')

def act(source,mode):
 """Bake original timing and torso accents on the project's existing gesture library."""
 poses=source.copy()
 # Shared loops preserve end keys. No retiming of stance bones.
 rhythm,side,sway={
  'Halo':([0,.09,.47,.88,.98,1],.28,-.14),
  'Orbit':([0,.29,.65,.72,.87,1],-.25,.11),
  'Crest':([0,.13,.31,.78,.96,1],.18,.21),
  'Eclipse':([0,.16,.21,.51,.94,1],-.30,-.13)
 }[mode]
 for j,q in enumerate(poses):
  t=j/(len(poses)-1)
  u=np.interp(t,np.linspace(0,1,6),rhythm)*(len(poses)-1)
  i=min(int(u),len(poses)-2)
  q[14:]=source[i,14:]*(1-(u-i))+source[i+1,14:]*(u-i)
  beat=sin(pi*t)**2
  a=side*beat*sin(2*pi*t-.3);b=sway*beat
  r=np.array([[cos(a),0,sin(a)],[0,1,0],[-sin(a),0,cos(a)]])@np.array([[cos(b),-sin(b),0],[sin(b),cos(b),0],[0,0,1]])
  pivot=np.array([0.,1.06,0.])
  q[14:,:,3]=(q[14:,:,3]-pivot)@r.T+pivot
  q[14:,:,:3]=r@q[14:,:,:3]
 assert np.isfinite(poses).all() and np.allclose(poses[[0,-1]],source[[0,-1]])
 return poses
