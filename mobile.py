"""Bake skinned poses and interleaved draw buffers from project glTF, never game logic."""
import numpy as np,struct,json,io,hashlib,shutil
from pathlib import Path
from PIL import Image
A=Path('assets');M=Path('out/mobile');M.mkdir(parents=True,exist_ok=True)
for name in ('basin','placements','Notices.txt'):shutil.copyfile(A/name,M/name)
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
 Image.fromarray(np.clip(a,0,255).astype('B')).save(M/n,'JPEG',quality=96)
def matrix(t,q,s):
 x,y,z,w=q/np.linalg.norm(q)
 m=np.eye(4)
 m[:3,:3]=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])*s
 m[:3,3]=t
 return m
def textile(albedo,relief,skin):
 # A restrained, fixed fabric relief highlight avoids another per-pixel sampler.
 col=Image.open(io.BytesIO(albedo)).convert('RGB')
 normals=Image.open(io.BytesIO(relief)).convert('RGB').resize(col.size)
 n=np.asarray(normals,dtype='f')/127.5-1
 lift=np.clip(n[:,:,1]*.57-n[:,:,0]*.24,.0-.21,.19)
 rgb=np.asarray(col,dtype='f')
 if skin: gain=np.array([1.025,1.01,.995])*(1+.38*lift[:,:,None])
 else: gain=np.array([1.12,1.115,1.105])*(1+lift[:,:,None])
 out=io.BytesIO()
 Image.fromarray(np.clip(rgb*gain,0,255).astype('B')).save(out,'PNG')
 return out.getvalue()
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
    pixels=(A/src['uri']).read_bytes() if 'uri' in src else view(src['bufferView'])
    if name in ('courier','travel') and 'normalTexture' in mat:
     normalImage=g['images'][g['textures'][mat['normalTexture']['index']]['source']]
     pixels=textile(pixels,view(normalImage['bufferView']),mat['name']=='Skin')
    tex=texture(pixels)
    if name.isdigit() and 'uri' not in src:kind=2
   if name=='gear8':kind=3
   flag={'Crescent':1,'Reed':2,'Bell':3,'Arc':4,'Cord':4,'AshFlight':5}.get(node.get('name'),0)
   parts=[pos,uv,tint,normal]
   if count:
    if 'skin' in node:parts+=[read(a['JOINTS_0']),read(a['WEIGHTS_0'])]
    else:parts+=[np.tile([len(joints)+extra.index(ni),0,0,0,1,0,0,0],(size,1))]
   v=np.column_stack(parts).astype('<f')
   assert np.isfinite(v).all() and idx.max()<size and len(idx)%3==0
   batches.append((kind,flag,tex,v,idx));total+=len(idx)//3
 if name in ('courier','travel'):
  body=np.concatenate([v for _,flag,_,v,_ in batches if not flag])
  sole=body[body[:,1]<.19]
  assert len(sole)>12
  toes=np.column_stack((sole[:,:3],np.ones(len(sole))))
  bones=sole[:,12:16].astype(int)
  def floor_y(pose):
   return np.min(((pose[bones,1]*toes[:,None,:]).sum(2)*sole[:,16:20]).sum(1))
 groups={}
 for kind,flag,tex,v,idx in batches:groups.setdefault((kind,flag,tex),[]).append((v,idx))
 batches=[]
 for (kind,flag,tex),parts in groups.items():
  v=np.concatenate([q[0] for q in parts])
  offsets=np.cumsum([0]+[len(q[0]) for q in parts])
  idx=np.concatenate([q[1].astype(np.int64)+o for q,o in zip(parts,offsets)])
  if kind==2:
   # Bits describe whole-cell layers that contribute any colour.
   mask=Image.open(M/tex)
   flag=int(v[:,1].min()<2.1)+2*int(v[:,10].min()<.98)+4*int(mask.getextrema()[1][1]>0)+8*int(mask.getextrema()[0][1]>0)
  if name.isdigit() and kind==0 and len(idx)>3900:
   # Split large shared building batches by spatial cluster. Keep crossing
   # triangles intact and use their actual bounds for conservative rejection.
   faces=idx.reshape(-1,3)
   centers=v[faces,:3].mean(1)
   cells=np.floor(centers[:,0]/24)*4096+np.floor(centers[:,2]/24)
   for key in np.unique(cells):
    pts=v[faces[cells==key].ravel()]
    unique,order=np.unique(pts.view('V48').ravel(),return_inverse=True)
    verts=unique.view('<f').reshape(-1,12)
    bounds=np.array([verts[:,:3].min(0),verts[:,:3].max(0)],'<f')
    batches.append((kind,pack(kind,0,len(verts),order.size)+string(tex)+bounds.tobytes()+verts.tobytes()+order.astype('<I').tobytes()))
   continue
  box=np.array([v[:,:3].min(0),v[:,:3].max(0)],'<f')
  # Keep the pickup and held object visually identical by sharing the same UV and mesh.
  if name=='travel' and 1<=flag<=4 and np.all(v[:,12]>=75):
   pickup=v[:,:12].copy()
   pickup[:,1]+={1:.14,2:.96,3:.161,4:.742}[flag]
   bounds=np.array([pickup[:,:3].min(0),pickup[:,:3].max(0)],'<f')
   drops[flag-1].append(pack(kind,0,len(v),len(idx))+string(tex)+bounds.tobytes()+pickup.tobytes()+idx.astype('<I').tobytes())
  batches.append((kind,pack(kind,flag,len(v),len(idx))+string(tex)+box.tobytes()+v.tobytes()+idx.astype('<I').tobytes()))
 clips=[]
 if count:
  inv=read(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
  parents={c:i for i,node in enumerate(nodes) for c in node.get('children',[])}
  for anim in g.get('animations',[]) or [dict(name='Idle',channels=[]),dict(name='Run',channels=[])]:
   tracks={}
   for c in anim['channels']:
    a=anim['samplers'][c['sampler']];tracks[c['target']['node'],c['target']['path']]=(read(a['input']).flatten(),read(a['output']))
   duration=max((float(t[0][-1]) for t in tracks.values()),default=.7)
   human=name in ('courier','travel')
   run=human and anim['name']=='Run'
   frames=41 if run else max(2,round(duration*24)+1)
   keys=[]
   for time in np.linspace(0,duration,frames):
    cache={};phase=time/duration
    # Resample each leg separately. The authored clip has eight planted frame
    # intervals per side, preceded by one repeated key. Preserve all joint rotations.
    def legclock(side):
     t=(phase+side)%1
     step=t/.265 if t<.265 else 1+(t-.265)/.735
     return ((step*.5+side)%1*16+1)/17*duration
    expression={
     'CrescentArc':(13,-20,6),'BellRise':(-8,18,-6),
     'BowDraw':(5,-9,2),'ReedReach':(-10,15,-4)
    }.get(anim['name'])
    beat=0
    if expression:
     keysT=[0,.22,.54,.78,1]
     k=min(3,int(np.searchsorted(keysT[1:],phase)))
     t=(phase-keysT[k])/(keysT[k+1]-keysT[k])
     vals=[0,*expression,0]
     beat=np.deg2rad(vals[k]+(vals[k+1]-vals[k])*t*t*(3-2*t))
    def prop(i,key,default):
     if (i,key) not in tracks:return np.array(nodes[i].get(key,default))
     local=time
     if run:
      bone=nodes[i].get('name','')
      local=duration*(1+phase*16)/17
      if bone.startswith(('pelvis.','upperleg','lowerleg','foot.')):local=legclock(.5 if bone.endswith('.L') else 0)
     ts,vs=tracks[i,key];j=np.searchsorted(ts,local)
     if j==0:return vs[0]
     if j==len(ts):return vs[-1]
     u=(local-ts[j-1])/(ts[j]-ts[j-1]);x,y=vs[j-1],vs[j]
     if key=='rotation' and np.dot(x,y)<0:y=-y
     return x*(1-u)+y*u
    def joint(i):
     if i not in cache:
      q=prop(i,'rotation',[0,0,0,1])
      if not tracks and anim['name']=='Run':
       angle={2:.56,3:-.56,4:-.27,5:.27,6:.35,7:-.35}.get(i,0)*np.sin(time/duration*2*np.pi)
       q=np.array([np.sin(angle/2),0.,0.,np.cos(angle/2)])
      m=matrix(prop(i,'translation',[0,0,0]),q,prop(i,'scale',[1,1,1]))
      world=joint(parents[i])@m if i in parents else m
      bone=nodes[i].get('name','')
      if human and bone=='root' and run:
       flight=max(0,(phase%.5-.265)/.235)
       world[1,3]+=.063*np.sin(flight*np.pi)
      if human and bone in ('spine04','neck01'):
       # Torso offset propagates through both arms, fingers and item sockets.
       yaw=beat+(.085*np.sin(phase*2*np.pi) if run else 0)
       tilt=.33*beat+(-.10 if run else 0)
       if bone=='neck01':yaw*=-.7;tilt*=-.72
       s,c=np.sin(yaw),np.cos(yaw);a,b=np.sin(tilt),np.cos(tilt)
       world[:3,:3]=np.array([[c,s*a,s*b],[0,b,-a],[-s,c*a,c*b]])@world[:3,:3]
      cache[i]=world
     return cache[i]
    pose=np.array([joint(j)@inv[k] for k,j in enumerate(joints)]+[joint(j) for j in extra],dtype='<f')[:,:3,:]
    if run:
     # Ground correction uses deformed shoes, including all four skin weights.
     lift=.063*np.sin(np.pi*max(0,(phase%.5-.265)/.235))
     pose[:,1,3]+=lift-floor_y(pose)
     assert abs(floor_y(pose)-lift)<.001
    assert np.isfinite(pose).all();keys.append(pose.tobytes())
   clips.append(string(anim['name'])+pack(frames)+b''.join(keys))
 if count:print(name,count,len(clips),total)
 (M/(name+'.mesh')).write_bytes(pack(count,len(clips),len(batches))+b''.join(clips)+b''.join(p[1] for p in sorted(batches,key=lambda p:p[0]==1)))
drops=[[] for _ in range(4)]
for f in A.glob('*.glb'):model(f)
for i,parts in enumerate(drops):
 assert parts
 (M/('pickup%d.mesh'%i)).write_bytes(pack(0,0,len(parts))+b''.join(parts))
# A camera-centred latitude strip using the existing shared material layout.
vs=[];idx=[]
for j in range(17):
 lat=j*np.pi/32
 for i in range(65):
  a=(i/64-.5)*2*np.pi
  vs.append([np.cos(lat)*np.cos(a),np.sin(lat),np.cos(lat)*np.sin(a),i/64,j/16,1,1,1,1,0,1,0])
  k=j*65+i
  if i and j:idx.extend([k-66,k-1,k,k,k-65,k-66])
(M/'dawn.mesh').write_bytes(pack(0,0,1,4,0,len(vs),len(idx))+string(texture((A/'horizon.jpg').read_bytes()))+bytes(24)+np.array(vs,'<f').tobytes()+np.array(idx,'<I').tobytes())
print('Mobile bytes',sum(f.stat().st_size for f in M.iterdir()))
