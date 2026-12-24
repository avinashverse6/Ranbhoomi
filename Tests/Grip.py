"""Check the host-exported meshes against the socket and sampled pose targets."""
from pathlib import Path
import numpy as np,struct,tempfile
src=Path('Assets/Scripts/Carving.cs').read_text()
assert 'Quaternion.Euler(71.8f,-31.8f,0)' in src and 'tool=Node(bones[8]' in src
assert 'tool.localPosition=Socket(lod.name)' in src
def rot(deg,axis):
 c,s=np.cos(np.radians(deg)),np.sin(np.radians(deg))
 return np.roll(np.roll(np.array([[1,0,0],[0,c,-s],[0,s,c]]),axis,0),axis,1)
def euler(x,y,z):return rot(y,1)@rot(x,0)@rot(z,2)
f=open(Path(tempfile.gettempdir())/'hand.bin','rb')
def mesh():
 n,t=struct.unpack('<ii',f.read(8))
 pts=np.array(list(struct.iter_unpack('<fffBBB',f.read(15*n))))[:,:3]
 f.read(t*4)
 return pts
blade=mesh()@euler(71.8,-31.8,0).T
axis=euler(71.8,-31.8,0)[:,1]
shoulder=np.array([.18,1.44,-.011])
elbow=np.array([.335,1.25,-.013])
for k,name in enumerate(['Nilan','Tara','Reva','Scout','Runner','Elder']):
 socket=np.array(struct.unpack('<fff',f.read(12)))
 delta=mesh()-socket
 along=delta@axis
 r=np.linalg.norm(delta-along[:,None]*axis,axis=1)[abs(along)<.05]
 assert r.min()>.012 and r.min()<.026
 if k<3:assert (r<.020).sum()>100
 minhead=10
 for stride,dash,blend in [(0,0,0),(-1,0,1),(1,0,1),(-1,1,1),(1,1,1)]:
  for swing in np.linspace(0,1,9):
   arm=euler(-stride*(27+13*dash)*.68-dash*3-blend*2-8-51*swing,16-swing*33,-27)
   forearm=arm@rot(-9-11*blend-13*swing,0)
   hand=shoulder+arm@(elbow-shoulder)+forearm@(socket-elbow)
   prop=hand+blade@forearm.T
   minhead=min(minhead,np.linalg.norm(prop-[0,1.68,0],axis=1).min())
   assert np.allclose(np.linalg.norm(prop-hand,axis=1),np.linalg.norm(blade,axis=1))
 print(name,'nearest finger mm',round(1000*r.min(),2),'head-centre clearance m',round(minhead,3))
 assert minhead>.145
