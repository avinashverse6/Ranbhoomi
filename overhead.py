"""Extract elevated opaque roof faces and large wall panels in game east/up/north coordinates."""
import numpy as np,struct
cells=[[] for _ in range(400)]
heights=None
def collect(v,idx,source):
   global heights
   if heights is None:
    heights=np.frombuffer(source.read_bytes(),dtype=[('h','<i2'),('c','5u1')],count=501*501,offset=4)['h'].reshape(501,501)*.01
   a,i=v,idx
   pts=a[i,:3].reshape(-1,3,3)*[1,1,-1]
   r=np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0])
   pts=pts[(np.abs(r[:,1])>.74)|(np.linalg.norm(r,axis=1)>2.4)]
   center=pts.mean(axis=1)
   x,z=np.rint((center[:,[0,2]]+1000)/4).astype(int).clip(0,500).T
   dh=center[:,1]-heights[z,x]
   for p in pts[(dh>1.35)&(dh<8.5)]:
    high=np.floor((p.max(0)[[0,2]]+1010)/100).astype(int).clip(0,19)
    low=np.floor((p.min(0)[[0,2]]+990)/100).astype(int).clip(0,19)
    for col in range(low[0],high[0]+1):
     for row in range(low[1],high[1]+1):cells[col+row*20].append(p)
def write(folder):
 with (folder/'overhead').open('wb') as out:
  for cell in cells:
   out.write(struct.pack('<I',len(cell)))
   out.write(np.array(cell,dtype='<f').tobytes())
 print('Camera roof faces, indexed copies and peak per cell',sum(map(len,cells)),max(map(len,cells)))
