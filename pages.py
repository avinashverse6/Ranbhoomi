"""Bake GLES static pages. Preserve order, UVs and each independently culled box."""
import numpy as np,struct
from pathlib import Path
root=Path('out/mobile')
def pack(*v):return struct.pack('<'+'I'*len(v),*v)
def convert(path):
 b=path.read_bytes()
 bones,clips,n=struct.unpack_from('<III',b)
 assert bones==clips==0
 cursor=12;used=0;page=0;index=0;total=0
 headers=[];vertices=[];indices=[]
 for _ in range(n):
  k,f,size,count,l=struct.unpack_from('<5I',b,cursor)
  info=b[cursor+16:cursor+44+l];cursor+=44+l
  v=np.frombuffer(b,'<f',12*size,cursor).reshape(-1,12);cursor+=48*size
  idx=np.frombuffer(b,'<I',count,cursor);cursor+=4*count
  assert np.isfinite(v).all() and idx.max()<size and count%3==0
  rows=np.zeros((size,28),np.uint8)
  rows[:,:20]=v[:,:5].view('u1').reshape(-1,20)
  rows[:,20:24]=np.rint(v[:,5:9].clip(0,1)*255)
  rows[:,24:27]=np.rint(v[:,9:12].clip(-1,1)*127).astype('i1').view('u1')
  _,first,order=np.unique(rows.view('V28').ravel(),return_index=True,return_inverse=True)
  local=order.ravel()[idx]
  assert len(first)<=65535
  if used+len(first)>65535:page+=1;used=0
  remap=(local+used).astype('<H')
  data=rows[first];decoded=data[remap.astype(int)-used]
  assert np.array_equal(decoded[:,:20],rows[idx,:20])
  assert abs(decoded[:,20:24]/255-v[idx,5:9]).max()<.002
  assert abs(decoded[:,24:27].view('i1')/127-v[idx,9:12]).max()<.004
  headers.append(pack(k,f,page,total-used,index,count)+info)
  vertices.append(data.tobytes());indices.append(remap.tobytes())
  used+=len(first);total+=len(first);index+=count
 assert cursor==len(b)
 out=pack(0,0,n,0x50414745,page+1,total,index)+b''.join(headers+vertices+indices)
 path.write_bytes(out)
 return len(b),len(out),total,index//3,page+1
def bake():
 sizes=np.array([convert(root/(str(i)+'.mesh')) for i in range(400)])
 print('Cell bytes before/after, vertices, triangles, pages',sizes.sum(0),'max',sizes.max(0))
