"""Rest-space sculpt of the original Mare skin. All changes are offline."""
import numpy as np

def fit(pos,norm,tint,mat,idx):
 p=pos.copy();x,y,z=pos.T
 def bell(a,b,r):return np.exp(-((a-b)/r)**2)
 def ramp(a,b,r):return np.clip((a-b)/r,0,1)
 # A wider jaw below the cheekbone, narrower throat, fuller poll.
 cheek=bell(z,1.305,.165)*bell(y,1.70,.15)
 p[:,0]*=1+.235*cheek-.105*bell(z,1,.17)*bell(y,1.59,.21)
 p[:,1]-=.068*cheek*ramp(1.82-y,0,.14)
 # Match bridle, forelock and eye contours to the elongated poll.
 mask=bell(y,1.72,.36)*ramp(z,.95,.28)
 p[:,2]+=.067*mask
 p[:,1]+=.039*mask-.042*ramp(z,1.46,.18)
 if mat=='Field.Iris':
  p[:,1]=1.783+(p[:,1]-1.783)*.69
  tint[y>1.776,:3]=[.55,.50,.42]
 if mat=='Field.Bay':
  # Warm narrow blaze and darker muzzle, model space across UV seams.
  blaze=bell(x,.043,.044)*ramp(z,1.32,.21)*ramp(y,1.55,.1)
  tint[:,:3]+=(blaze*.35)[:,None]
  p[:,1]+=.036*bell(z,.923,.184)*ramp(y,1.46,.28)
  p[:,0]*=1-.092*bell(z,1.479,.118)*ramp(y,1.36,.14)
  # Separate the crest of the hip and the muscular shoulder, taper the
  # barrel below the saddle, keep the underside of the hooves unchanged.
  hip=bell(z,-.681,.214)*bell(y,1.21,.36)
  shoulder=bell(z,.576,.21)*bell(y,1.19,.36)
  flank=bell(z,-.356,.15)*bell(y,1.16,.19)
  p[:,0]*=1+.089*hip+.072*shoulder-.139*flank
  p[:,1]+=.047*bell(z,-.65,.214)*ramp(y,1.20,.31)
  p[:,1]+=.034*bell(z,.42,.21)*ramp(y,1.28,.23)
  p[:,2]+=.082*bell(z,-.98,.15)*bell(y,1.02,.18)
  # Dark stockings, shaded jaw and warm copper dapples.
  coat=.50+.43*ramp(y,.26,.49)+.115*shoulder+.062*hip-.143*flank
  coat-=.39*ramp(z,1.39,.245)+.18*bell(z,1.18,.11)*bell(y,1.77,.15)
  coat+=.048*np.sin(z*41+y*7)*np.sin(y*33+x*11)
  tint[:,:3]*=coat[:,None]*[.91,.84,.83]
 if mat=='Field.Ironwood':
  tail=ramp(-z,1,.16)
  p[:,0]*=1+1.2*tail
  p[:,0]+=.058*tail*np.sin(y*4.9)
  p[:,2]-=.11*tail*bell(y,.39,.4)
 # Smooth displaced surface normals, retaining UV seams.
 faces=idx.reshape(-1,3);a,b,c=p[faces].transpose(1,0,2)
 ns=np.cross(b-a,c-a)
 out=np.zeros_like(p)
 for j in range(3):np.add.at(out,faces[:,j],ns)
 mag=np.linalg.norm(out,axis=1)
 out/=np.maximum(1e-10,mag[:,None])
 out[(out*norm).sum(1)<0]*=-1
 out[mag<1e-8]=norm[mag<1e-8]
 return p,out,np.clip(tint,0,1)

def blanket():
 """One fitted saddle textile with two jacquard borders, on the Back joint."""
 import io
 from PIL import Image
 v=[];f=[]
 for i,a in enumerate(np.linspace(-1.58,1.58,25)):
  for j,z in enumerate(np.linspace(-.415,.368,13)):
   x=.392*np.sin(a)
   y=1.133+.43*np.cos(a)+.046*(z/.42)**2
   v.append([x,y,z,i/24,j/12,1,1,1,1,np.sin(a),np.cos(a),0,1,0,0,0,1,0,0,0])
   if i*j:
    k=len(v)-1;f.extend([k-14,k-13,k,k-14,k,k-1])
 y,x=np.mgrid[:256,:512];d=np.minimum(np.minimum(x,511-x),np.minimum(y,255-y))
 c=np.where((d<6)[:,:,None],[54,29,19],[35,63,72])
 c[(d==8)|(d==11)|(d==26)|(d==29)]=[185,151,94]
 c[(d>11)&(d<26)&(abs((x+y)%14-7)+abs((x-y)%14-7)<6)]=[173,102,59]
 c=np.clip(c+np.random.default_rng(922).normal(0,5,(256,512,1)),0,255)
 buf=io.BytesIO();Image.fromarray(c.astype('B')).save(buf,'PNG')
 return np.array(v,'<f'),np.array(f,'<I'),buf.getvalue()

def saddle(keys,inv):
 """Two-link seated pose adjustment. Preserve each authored thigh and shin length."""
 import gait
 bind=np.linalg.inv(inv)[:,:3,3]
 poses=np.frombuffer(b''.join(keys),'<f').reshape(len(keys),80,3,4).copy()
 for pose in poses:
  for side,hip in [(1,2),(-1,8)]:
   def pt(i):return pose[i]@np.r_[bind[i],1.]
   for root,goal in [(hip,[side*.458,.34,.167]),(hip+2,[side*.485,-.082,.08])]:
    origin=pt(root)
    bone=pt(root+2)-origin
    rotation=gait.align(bone.copy(),np.asarray(goal)-origin)
    indices=slice(root,hip+5)
    pose[indices,:,3]=(pose[indices,:,3]-origin)@rotation.T+origin
    pose[indices,:,:3]=rotation@pose[indices,:,:3]
    assert abs(np.linalg.norm(pt(root+2)-origin)-np.linalg.norm(bone))<1e-5
   # Keep boots upright instead of inheriting the spread of both parent bones.
   foot=hip+4
   ankle=pt(foot)
   pose[foot,:,:3]=np.eye(3)
   pose[foot,:,3]=ankle-bind[foot]
   assert side*ankle[0]>.46
 return poses
