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

def support(keys,sole,clip):
 """Contact fit for the split shin and rigid shoe. No runtime solver."""
 run=clip=='Run'
 length=4.86 if run else 1.23
 reach=4 if run else 9
 poses=np.frombuffer(b''.join(keys),'<f').reshape(41,-1,3,4).copy()
 for side,ankle in enumerate((6,12)):
  v=sole[(sole[:,0]*(1-2*side)>0)&(sole[:,1]<.17)]
  def skin():
   return ((poses[:,v[:,12:16].astype(int)]*np.c_[v[:,:3],np.ones(len(v))][None,:,None,None,:]).sum(4)*v[None,:,16:20,None]).sum(2)
  pts=skin()
  centre=(4 if run else 11)+side*20
  frame=(np.arange(41)-centre+20)%40-20
  mean=pts.mean(1)
  target=mean[np.abs(frame[:41])<=reach][:,[0,2]].mean(0)
  # Fit a constant world-space support patch over the loaded part of the step.
  # End corrections gradually outside stance, keeping the original swing.
  t=np.clip((reach+4-abs(frame))/4,0,1)
  gain=t*t*(3-2*t)
  def shift(axis,delta):
   poses[:,ankle-3:ankle+1,axis,3]+=delta[:,None]*[.18,.44,.8,1.]
  shift(0,np.clip(target[0]-mean[:,0],-.047,.047)*gain)
  shift(2,np.clip(target[1]-frame*length/40-mean[:,2],-.105,.105)*gain)
  if run:
   # The retargeted trailing toe briefly crossed the floor during flight.
   clearance=.095*np.exp(-((abs(frame)-19.)/3.4)**2)
   shift(1,np.maximum(0,clearance-pts[:,:,1].min(1)))
  assert skin()[:,:,1].min()>-.001
 poses[-1]=poses[0]
 return [v.tobytes() for v in poses]

def side_step(keys,inv,labels,sole,diagonal=0,run=False):
 """Bake a camera-relative weight transfer. Keep chest and sockets untouched."""
 a=np.frombuffer(b''.join(keys),'<f').reshape(41,-1,3,4).copy()
 bind=np.linalg.inv(inv)[:,:3,3]
 for side,sign in enumerate((1,-1)):
  hip,mid,knee,shin,ankle=[labels.index(n+'.'+('L','R')[side]) for n in ('upperleg01','upperleg02','lowerleg01','lowerleg02','foot')]
  assert ankle==6+side*6
  v=sole[(sole[:,0]*sign>0)&(sole[:,1]<.17)]
  def shoe():
   return ((a[:,v[:,12:16].astype(int)]*np.c_[v[:,:3],np.ones(len(v))][None,:,None,None,:]).sum(4)*v[None,:,16:20,None]).sum(2)
  t=(np.arange(41)-(4 if run else 11)-20*side+20)%40-20
  sweep=np.where(abs(t)<=10,t,np.sign(t)*(20-abs(t)))
  swing=np.sin(np.maximum(abs(t)-10,0)*np.pi/20)**2
  if run:
   # Narrower support window and longer flight in the running clip.
   sweep=np.where(abs(t)<=5,t,np.sign(t)*5*(20-abs(t))/15)
   swing=np.sin(np.maximum(abs(t)-5,0)*np.pi/30)**2
  dx,dz=.019*sweep,np.zeros_like(sweep)
  if diagonal:
   dx=sweep*(.052 if run else .017)*diagonal
   dz=-sweep*(.052 if run else .017)
  lift=(.144 if run else .078)*swing
  for j,p in enumerate(a):
   h=p[hip]@np.r_[bind[hip],1.]
   foot=np.array([sign*(.245 if diagonal else .26)+dx[j],.087+lift[j],.014+sign*.032+dz[j]])
   # Two segment knee solve with a forward bend. Allow a small extension
   # when the source pelvis rises near the edge of the support patch.
   d=foot-h
   axis=d/np.linalg.norm(d)
   bend=np.array([sign*.18,0.,1.])
   bend-=axis*(axis@bend)
   bend/=np.linalg.norm(bend)
   half=(np.linalg.norm(bind[knee]-bind[hip])+np.linalg.norm(bind[ankle]-bind[knee]))*.5
   k=h+.5*d+bend*np.sqrt(max(.0025,half**2-.25*(d@d)))
   for group,b,e,start,end in [([hip,mid],hip,knee,h,k),([knee,shin],knee,ankle,k,foot)]:
    r=align(bind[e]-bind[b],end-start)
    p[group,:,:3]=r
    p[group,:,3]=start-r@bind[b]
   p[ankle,:,:3]=np.eye(3)
   p[ankle,:,3]=foot-bind[ankle]
  pts=shoe()
  for axis in (0,2):
   mean=pts[:,:,axis].mean(1)
   goal=mean[(4 if run else 11)+20*side]+(dx if axis==0 else dz)
   a[:,ankle-3:ankle+1,axis,3]+=(goal-mean)[:,None]*[.18,.44,.8,1.]
  a[:,ankle-3:ankle+1,1,3]+=(lift-shoe()[:,:,1].min(1))[:,None]*[.18,.44,.8,1.]
  assert shoe()[:,:,1].min()>-.003
 a[-1]=a[0]
 return a
