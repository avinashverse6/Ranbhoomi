"""Personalised features, cloth folds and hand-stitched travel gear for the Dhara cast."""
from math import *
import numpy as np

def dress(name,a,v,c,uv,faces):
 fine=name in ('Guard','Ranger','Court')
 look=('Guard','Ranger','Court','Scout','Runner','Elder').index(name)%3
 size=np.array([[1.01,1,1.018],[.894,.102/.107,.915],[1.13,.11/.107,1.114]])[look]
 x,y,z=(v/size).T
 face=(a[:,4]==9)&(z<-.065)
 def spot(u,h,w,d):
  return np.exp(-((np.abs(x)-u)/w)**2-((y-h)/d)**2)*face
 # Relief at the temples, jaw, cheekbones and chin. Preserve the mouth and eyelid seam.
 cheek=spot(.046,1.63,.026,.021)
 brow=spot(.032,1.68,.029,.012)
 jaw=spot(.036,1.577,.035,.023)
 v[:,2]-=(.004*brow+[.002,.005,-.001][look]*cheek+[.004,-.002,.006][look]*jaw)
 v[:,0]+=np.sign(x)*[.002,-.003,.003][look]*jaw
 c+=cheek[:,None]*[13,2,0]+brow[:,None]*[6,3,1]
 c*=1-.12*spot(.031,1.65,.016,.005)[:,None]
 ear=spot(.074,1.64,.016,.038)
 c+=ear[:,None]*[8,-2,0]
 if look==2:c*=1-.16*spot(.034,1.583,.021,.024)[:,None]
 # Taper the lip shading toward the cheek, preserve a fine cupid line.
 mouth=(a[:,3]==[0x743f34,0x914942,0x5e3026][look])
 c[mouth]=c[mouth]*.53+np.array([[154,89,64],[183,122,89],[110,66,47]][look])*.47
 c[face]*=1+.05*np.sin(380*x[face,None]+48*y[face,None])
 c[face]*=1-.13*spot(.031,1.671,.022,.009)[face,None]
 # Field-worn seams at elbow and boot joints, material-dependent colour blocking.
 for h,w in [(1.27,.085),(.45,.066),(.23,.032)]:
  edge=np.exp(-((y-h)/w)**2)*np.minimum(1,np.abs(x)*6)
  creases=np.cos(y*158+np.sin(62*z)+8*x)
  c*=1+(.083*edge*creases)[:,None]
  v[:,0]+=.0024*edge*creases*np.sign(x)
 if not fine:return a,v,c,uv,faces
 extras=[];indices=[]
 def patch(n,m,point,tone,bone=10):
  offset=len(v)+len(extras)
  for j in range(m+1):
   for i in range(n+1):
    t=i/n;s=j/m
    xx,yy,zz=point(t,s)
    color=tone(t,s) if callable(tone) else tone
    extras.append((*([xx,yy,zz]*size),*color,t,s,bone))
    if i and j:
     k=offset+j*(n+1)+i
     indices.extend([(k-n-2,k-1,k),(k-n-2,k,k-n-1)])
 # A shaped shoulder yoke covers the exposed sleeve seams. Thin hems follow each fold.
 cloth=[[53,83,95],[102,113,85],[91,67,52]][look]
 hem=[[168,128,85],[193,181,131],[149,119,81]][look]
 def mantle(t,s):
  q=t*tau;drop=[.175,.128,.209][look]
  r=.085+s*(.146+.009*cos(q*9))
  return r*sin(q),1.527-drop*s*s-.049*s*cos(q)-.027*sin(q+look),-.009-(.092+.085*s+.004*sin(14*q))*cos(q)
 patch(80,24,mantle,lambda t,s:hem if .90<s<.96 or .16<s<.18 else np.multiply(cloth,1+.16*cos(13*tau*t+4*s)))
 # Leather shoulder straps, dark bound edges, brass studs and a shaped flap.
 leather=[[101,62,41],[86,53,42],[72,50,34]][look]
 for side in [-1,1]:
  def sling(t,s):
   return side*(.119+.055*s)+.034*(t-.5),1.476-.377*s,.146+.026*sin(s*pi)-.027*s-.032*(s-.5)**2
  patch(10,25,sling,lambda t,s:hem if (t==.1 or t==.9) and int(s*25)%2==0 else leather)
 def bag(t,s):
  q=t*tau
  return .01+.14*copysign(abs(cos(q))**.43,cos(q))*(.95+.07*sin(s*pi)),1.096+s*.26,.17+.061*copysign(abs(sin(q))**.5,sin(q))+.014*sin(s*pi)
 patch(48,22,bag,lambda t,s:hem if s<.07 or s>.93 else np.multiply(leather,.92+.09*sin(23*t+2*s)))
 def flap(t,s):
  q=(t-.5)*2
  return .01+.142*q,1.365-.127*s+.026*q*q*s,.147+.107*sin(s*1.79)-.011*q*q
 patch(36,18,flap,lambda t,s:hem if s>.94 else np.multiply(leather,1.24))
 for side in [-1,1]:
  patch(6,14,lambda t,s:(.01+.077*side+.022*(t-.5),1.257-.143*s,.26-.029*s),lambda t,s:hem if .19<s<.38 else [64,41,29])
 # Soft rolled bedding, secured with two straps.
 if look!=1:
  def roll(t,s):
   q=t*tau
   return (s-.5)*.365,1.389+.054*cos(q),.174+.055*sin(q)
  patch(32,56,roll,lambda t,s:leather if .27<abs(s-.5)<.33 else np.multiply(hem,.81+.08*cos(12*tau*t+6*s)))
 # Add recessed, shaded irises directly over the fitted two eye surfaces.
 for side in (-1,1):
  sel=((a[:,3]==0x22150c)|(a[:,3]==0xb19b86))&(v[:,0]*side>0)
  eye=v[sel]/size
  if not len(eye):continue
  cx,cy,cz=eye[eye[:,2].argsort()[:6]].mean(0)
  c[sel]=[143,122,101]
  def iris(t,s):
   r=.00635*s
   return cx+r*cos(tau*t),cy+.0003+r*sin(tau*t),cz-.0011+r*r/.032
  patch(26,8,iris,lambda t,s:[162,145,123] if .34<t<.41 and .34<s<.58 else [25,20,17] if s<.63 or s>.88 else [85,51,29],9)
 e=np.array(extras);n=len(e);weights=np.zeros((n,7));weights[:,4]=weights[:,5]=e[:,8];weights[:,6]=1
 # Project pack leather into its own quadrant of the garment atlas.
 e[81*25:,6:8]=.52+.46*e[81*25:,6:8]
 e[e[:,8]==9,6:8]=.022
 return np.vstack([a,weights]),np.vstack([v,e[:,:3]]),np.vstack([c,e[:,3:6]]),np.vstack([uv,e[:,6:8]]),np.vstack([faces,indices])
