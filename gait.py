"""Transfer sampled Quaternius leg directions to the split HM08 chains."""
import json,numpy as np
from pathlib import Path
cycles=json.loads(Path('cast/steps.json').read_text())
def align(a,b):
 a=a/np.linalg.norm(a);b=b/np.linalg.norm(b)
 x,y,z=np.cross(a,b)
 k=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
 return np.eye(3)+k+(k@k)/(1+a@b)
def transfer(pose,inv,labels,clip,frame):
 bind=np.linalg.inv(inv)[:,:3,3]
 src=np.asarray(cycles[clip][frame%40])
 for side,points in zip(('L','R'),src):
  hip,mid,knee,shin,ankle=[labels.index(n+'.'+side) for n in ('upperleg01','upperleg02','lowerleg01','lowerleg02','foot')]
  pivot=pose[hip]@np.r_[bind[hip],1.]
  for j,(head,end) in enumerate(((hip,knee),(knee,ankle))):
   v=points[j+1]-points[j]
   r=align(bind[end]-bind[head],v)
   pose[[head,mid if j==0 else shin],:,:3]=r
   pose[[head,mid if j==0 else shin],:,3]=pivot-r@bind[head]
   pivot+=r@(bind[end]-bind[head])
  # Rest pitch of the source ankle-to-ball segment on the contact frame.
  r=align(np.array([0.,-.097,.139]),points[3]-points[2])
  pose[ankle,:,:3]=r
  pose[ankle,:,3]=pivot-r@bind[ankle]
