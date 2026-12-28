"""Transfer sampled Quaternius body axes to the split HM08 chains."""
import json,numpy as np
from pathlib import Path
cycles=json.loads(Path('cast/body.json').read_text())
def align(a,b):
 a=a/np.linalg.norm(a);b=b/np.linalg.norm(b)
 x,y,z=np.cross(a,b)
 k=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
 return np.eye(3)+k+(k@k)/(1+a@b)
def transfer(pose,inv,labels,clip,frame):
 bind=np.linalg.inv(inv)[:,:3,3]
 take=cycles[clip];sample=take[frame%40]
 src=np.asarray(sample[:2])
 root,spine,head=np.asarray(sample[2])
 # Cancel net translation, retaining bounded lateral weight shift.
 f=(frame%40)/40
 center=(1-f)*np.asarray(take[0][2][0])+f*np.asarray(take[-1][2][0])
 pose[:,0,3]+=np.clip(root[0]-center[0],-.04,.04)
 def point(j):return pose[j]@np.r_[bind[j],1.]
 def turn(group,pivot,r):
  pose[group,:,3]=(pose[group,:,3]-pivot)@r.T+pivot
  pose[group,:,:3]=r@pose[group,:,:3]
 def basis(right,up):
  z=np.cross(right,up);z/=np.linalg.norm(z)
  y=up/np.linalg.norm(up)
  return np.column_stack((np.cross(y,z),y,z))
 assert labels[20]=='upperarm01.L' and labels[45]=='upperarm01.R' and labels[73]=='head'
 torso=point(14)
 chest=basis(src[0,4]-src[1,4],spine-root)
 old=basis(point(20)-point(45),point(70)-torso)
 turn(slice(14,None),torso,chest@old.T)
 turn(slice(70,74),point(70),align(point(73)-point(70),head-spine))
 # Match limb axes while retaining the authored hand roll and socket offsets.
 for side,base,end,extra in [(0,20,43,[75]),(1,45,70,[76,77,78])]:
  for k in (0,1):
   j=base+2*k
   target=src[side,5+k]-src[side,4+k]
   target[0]=target[0]*.62+(.014 if side==0 else -.014)
   pivot=point(j)
   turn(list(range(j,end))+extra,pivot,align(point(j+2)-pivot,target))
 for side,points in zip(('L','R'),src):
  hip,mid,knee,shin,ankle=[labels.index(n+'.'+side) for n in ('upperleg01','upperleg02','lowerleg01','lowerleg02','foot')]
  pivot=pose[hip]@np.r_[bind[hip],1.]
  for j,(head,end) in enumerate(((hip,knee),(knee,ankle))):
   v=points[j+1]-points[j]
   if clip=="Idle":v[0]*=.53
   r=align(bind[end]-bind[head],v)
   pose[[head,mid if j==0 else shin],:,:3]=r
   pose[[head,mid if j==0 else shin],:,3]=pivot-r@bind[head]
   pivot+=r@(bind[end]-bind[head])
  # Rest pitch of the source ankle-to-ball segment on the contact frame.
  r=align(np.array([0.,-.097,.139]),points[3]-points[2])
  pose[ankle,:,:3]=r
  pose[ankle,:,3]=pivot-r@bind[ankle]
