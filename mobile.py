"""Bake skinned poses and interleaved draw buffers from project glTF, never game logic."""
import numpy as np,struct,json,io,hashlib,shutil
from pathlib import Path
from PIL import Image
A=Path('assets');M=Path('out/mobile');M.mkdir(parents=True,exist_ok=True)
for name in ('basin','placements','Notices.txt'):shutil.copyfile(A/name,M/name)
sky=np.fromfile(A/'sky',dtype=np.uint8).reshape(6,512,512,4)
for i,face in enumerate(sky):
 Image.fromarray(face[:,:,:3]).save(M/('sky'+str(i)),'JPEG',quality=91)
def pack(*v):return struct.pack('<'+'I'*len(v),*v)
def string(s):return pack(len(s))+s.encode('ascii')
def texture(data):
 name='t'+hashlib.sha256(data).hexdigest()[:24]
 if not (M/name).exists():(M/name).write_bytes(data)
 return name
white=io.BytesIO();Image.new('RGB',(1,1),'white').save(white,'PNG');white=texture(white.getvalue())
for n in ('grass_ground','brown_mud_03','grass_path_2','rocky_terrain_02','ganges_river_pebbles'):
 im=Image.open('data/'+n+'.jpg').convert('RGB').resize((1024,1024))
 a=np.array(im,dtype=np.float32);a*=np.array([.97,1,.95])*130/a.mean((0,1))
 Image.fromarray(np.clip(a,0,255).astype('B')).save(M/n,'JPEG',quality=94)
def matrix(t,q,s):
 x,y,z,w=q/np.linalg.norm(q)
 m=np.eye(4)
 m[:3,:3]=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])*s
 m[:3,3]=t
 return m
def model(path):
 name=path.stem
 if name in ['Court','Guard','Ranger','gear7']:return
 raw=path.read_bytes();n=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+n]);data=raw[n+28:]
 def view(i):
  v=g['bufferViews'][i];return data[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]
 def read(i):
  a=g['accessors'][i];return np.frombuffer(view(a['bufferView']),{5126:'<f',5125:'<I',5123:'<H',5121:'B'}[a['componentType']]).reshape(a['count'],-1)
 nodes=g['nodes'];skin=g.get('skins',[{}])[0];joints=skin.get('joints',[])
 extra=[i for i,o in enumerate(nodes) if joints and 'mesh' in o and 'skin' not in o]
 count=len(joints)+len(extra);assert count<=80
 batches=[];total=0
 for ni,node in enumerate(nodes):
  if 'mesh' not in node:continue
  for prim in g['meshes'][node['mesh']]['primitives']:
   a=prim['attributes'];pos=read(a['POSITION']);normal=read(a['NORMAL']);idx=read(prim['indices']).flatten()
   size=len(pos);uv=read(a['TEXCOORD_0']) if 'TEXCOORD_0' in a else np.zeros((size,2))
   tint=read(a['COLOR_0'])/255 if 'COLOR_0' in a else np.ones((size,4))
   mat=g['materials'][prim['material']];pbr=mat.get('pbrMetallicRoughness',{})
   tint=np.power(np.clip(tint*pbr.get('baseColorFactor',[1]*4),0,1),1/2.2)
   tex=white;kind=1 if mat.get('alphaMode')=='MASK' else 0
   if 'baseColorTexture' in pbr:
    src=g['images'][g['textures'][pbr['baseColorTexture']['index']]['source']]
    tex=texture((A/src['uri']).read_bytes() if 'uri' in src else view(src['bufferView']))
    if name.isdigit() and 'uri' not in src:kind=2
   if name=='gear8':kind=3
   flag={'Crescent':1,'Reed':2,'Bell':3,'Arc':4,'Cord':4,'AshFlight':5}.get(node.get('name'),0)
   parts=[pos,uv,tint,normal]
   if count:
    if 'skin' in node:parts+=[read(a['JOINTS_0']),read(a['WEIGHTS_0'])]
    else:parts+=[np.tile([len(joints)+extra.index(ni),0,0,0,1,0,0,0],(size,1))]
   v=np.column_stack(parts).astype('<f')
   assert np.isfinite(v).all() and idx.max()<size and len(idx)%3==0
   batches.append((kind,pack(kind,flag,size,len(idx))+string(tex)+v.tobytes()+idx.astype('<I').tobytes()));total+=len(idx)//3
 clips=[]
 if count:
  inv=read(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
  parents={c:i for i,node in enumerate(nodes) for c in node.get('children',[])}
  for anim in g.get('animations',[]) or [dict(name='Idle',channels=[]),dict(name='Run',channels=[])]:
   tracks={}
   for c in anim['channels']:
    a=anim['samplers'][c['sampler']];tracks[c['target']['node'],c['target']['path']]=(read(a['input']).flatten(),read(a['output']))
   duration=max((float(t[0][-1]) for t in tracks.values()),default=.7)
   frames=max(2,round(duration*24)+1)
   keys=[]
   for time in np.linspace(0,duration,frames):
    cache={}
    def prop(i,key,default):
     if (i,key) not in tracks:return np.array(nodes[i].get(key,default))
     ts,vs=tracks[i,key];j=np.searchsorted(ts,time)
     if j==0:return vs[0]
     if j==len(ts):return vs[-1]
     u=(time-ts[j-1])/(ts[j]-ts[j-1]);x,y=vs[j-1],vs[j]
     if key=='rotation' and np.dot(x,y)<0:y=-y
     return x*(1-u)+y*u
    def joint(i):
     if i not in cache:
      q=prop(i,'rotation',[0,0,0,1])
      if not tracks and anim['name']=='Run':
       angle={2:.56,3:-.56,4:-.27,5:.27,6:.35,7:-.35}.get(i,0)*np.sin(time/duration*2*np.pi)
       q=np.array([np.sin(angle/2),0.,0.,np.cos(angle/2)])
      m=matrix(prop(i,'translation',[0,0,0]),q,prop(i,'scale',[1,1,1]))
      cache[i]=joint(parents[i])@m if i in parents else m
     return cache[i]
    pose=np.array([joint(j)@inv[k] for k,j in enumerate(joints)]+[joint(j) for j in extra],dtype='<f')[:,:3,:]
    assert np.isfinite(pose).all();keys.append(pose.tobytes())
   clips.append(string(anim['name'])+pack(frames)+b''.join(keys))
 if count:print(name,count,len(clips),total)
 (M/(name+'.mesh')).write_bytes(pack(count,len(clips),len(batches))+b''.join(clips)+b''.join(p[1] for p in sorted(batches,key=lambda p:p[0]==1)))
for f in A.glob('*.glb'):model(f)
print('Mobile bytes',sum(f.stat().st_size for f in M.iterdir()))
