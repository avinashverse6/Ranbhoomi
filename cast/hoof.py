import numpy as np,struct
for name in ['Mare','Tusker','Rath']:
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
 v=np.concatenate(parts)
 for gait in (['Walk'] if name=='Tusker' else ['Walk','Trot']):
  a=clips[name+'_'+gait]
  assert len(a)==33 and np.allclose(a[0],a[-1],atol=1e-5)
  trot=gait=='Trot'
  cycle,count=(3.05,14) if name=='Tusker' else (5.2,6) if trot else (2.4,12)
  for j,root in enumerate([15,18,21,24] if name=='Tusker' else [6,9,12,15]):
   shift=([0,12,4,16] if trot else [0,8,16,24])[j]
   u=v[(v[:,1]<.16)&(v[:,12]==root+2)]
   assert len(u)>10
   stance=a[(np.arange(count+1)-shift)%32]
   p=((stance[:,u[:,12:16].astype(int)]*np.c_[u[:,:3],np.ones(len(u))][None,:,None,None,:]).sum(4)*u[None,:,16:20,None]).sum(2)
   drift=np.ptp(p[:,:,2].mean(1)+np.arange(count+1)*cycle/32)
   error=np.abs(p[:,:,1].min(1)).max()
   print(name,gait,j,'stance drift / height',round(drift,5),round(error,5))
   assert drift<.02 and error<.025
