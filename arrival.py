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
 rings([(-5,.01,.01,1.2,copper),(-3.9,1.14,.53,.55,copper),(-2.1,1.72,.88,.1,teal),(1.9,1.72,.98,.08,teal),(3.6,1.14,.54,.2,copper),(5,.03,.02,.8,red)],24,hull)
 rings([(.83,1.6,2.88,dark),(.96,1.76,3.17,copper),(1.03,1.75,3.15,ivory),(1.05,.01,.01,teal)],32,dome)
 for side in (-1,1):
  for k in range(7):
   # Overlapping feather panels, swept aft in a fan.
   root=-2.6+k*.74;tip=root+2.25
   span=side*(6.7-k*.49)
   i=len(v)
   for x,y,z in [(side,0,root),(side*3.5,.31,root+.47),(span,1.17,tip),(span*.97,1.08,tip+.25),(side*3,.2,root+1.44),(side,-.1,root+1.28)]:
    add([x,y,z],ivory if k%3==0 else teal if k%3==1 else red)
   for j in range(1,5):tri.append([i,i+j,i+j+1])
   cable(v[i+1],v[i+2],.045,copper)
  for z in (-1.27,0,1.27):cable([side*1.07,1,z],[side*1.07,2.17,z],.065,copper)
  for z in np.linspace(-2.6,2.6,9):
   cable([side*1.53,.27,z],[side*1.5,.75,z],.066,ivory)
  cable([side*.73,.94,2],[side*1.13,3.45,4.73],.08,copper)
  for j in range(3):
   i=len(v)
   for t in (0,.33,.66,1):
    for h in (0,.33):add([side*(1.1+t*.49),3.3-j*.43-h+.13*sin(6*t),4.59+t*2.7-j*.17],red if j!=1 else ivory)
   for k in range(i,i+6,2):tri.extend([[k,k+1,k+2],[k+2,k+1,k+3]])
 rings([(2.09,1.76,2.39,copper),(2.18,1.75,2.38,red),(2.39,1.29,1.73,red),(2.71,1,1.39,teal),(3.14,.32,.57,copper),(3.7,.02,.02,ivory)],24,dome)
 save('Pushpak');init()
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
