import numpy as np,struct
for name in ['travel','courier']:
 d=open('out/mobile/'+name+'.mesh','rb').read()
 B,N,P=struct.unpack_from('<3I',d);i=12;clips={};parts=[]
 for _ in range(N):
  k=struct.unpack_from('<I',d,i)[0];i+=4
  c=d[i:i+k].decode();i+=k
  t=struct.unpack_from('<I',d,i)[0];i+=4
  clips[c]=np.frombuffer(d,'<f',t*B*12,i).reshape(t,B,3,4);i+=t*B*48
 for _ in range(P):
  kind,flag,v,t,k=struct.unpack_from('<5I',d,i);i+=44+k
  if flag in (0,100):parts.append(np.frombuffer(d,'<f',v*20,i).reshape(v,20))
  i+=v*80+t*4
 body=np.concatenate(parts)
 for sign in (1,-1):
  v=body[(body[:,1]<.17)&(body[:,0]*sign>0)]
  for clip in ('Walk','Run','Idle'):
   a=clips[clip]
   pts=((a[:,v[:,12:16].astype(int)]*np.c_[v[:,:3],np.ones(len(v))][None,:,None,None,:]).sum(4)*v[None,:,16:20,None]).sum(2)
   y=pts[:,:,1].min(1);z=pts[:,:,2].mean(1)
   print(name,clip,'foot height',y[::4].round(2),'z',z[::4].round(2),'loop',np.max(abs(pts[0]-pts[-1])))
   assert np.max(abs(pts[0]-pts[-1]))<.002 and y.min()>=-.001 and (clip=="Idle" or y.max()>.05)
   if sign<0 or clip=='Idle':continue
   if clip=='Run':assert abs(z[0]-z[8]-4.86*.2)<.08
   else:assert abs(z[0]-z[16]-1.23*.4)<.06
 for cue in ("BowDraw","AltBowDraw"):
  v=clips[cue]
  for samples in (v,(v[1:]+v[:-1])*.5):
   grip=samples[:,66]@np.array([-.5077314,.9932997,.27278182,1.])
   guide=samples[:,75,:,3]-grip
   drift=np.linalg.norm(grip-samples[:,79,:,3],axis=1)
   alignment=np.sum(guide*samples[:,79,:,1],1)/np.linalg.norm(guide,axis=1)
   print(name,cue,len(samples),"max anchor error",drift.max(),"min direction agreement",alignment.min())
   assert drift.max()<.0001 and alignment.min()>.99
 for side in (-1,1):
  shoe=body[(body[:,1]<.17)&(side*body[:,0]>0)]
  def skin(key):
   matrices=clips[key][:,shoe[:,12:16].astype(int)]
   return ((matrices*np.c_[shoe[:,:3],np.ones(len(shoe))][None,:,None,None,:]).sum(4)*shoe[None,:,16:20,None]).sum(2)
  old=skin('Seated');new=skin('Saddle')
  print(name,'Saddle',side,'minimum signed lateral shoe offset',np.min(old[:,:,0]*side),np.min(new[:,:,0]*side))
  assert np.isfinite(new).all() and np.min(new[:,:,0]*side)>.394
  assert np.max(np.abs(new[0]-new[-1]))<.003
