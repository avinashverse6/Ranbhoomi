"""Bake skinned poses and interleaved draw buffers from project glTF, never game logic."""
import acting,overhead,apparel,gait,district,equine,relics
import numpy as np,struct,json,io,hashlib,shutil
from pathlib import Path
from PIL import Image,ImageFilter
A=Path('assets');M=Path('out/mobile');M.mkdir(parents=True,exist_ok=True)
for name in ('basin','placements','Notices.txt'):shutil.copyfile(A/name,M/name)
with (M/'Notices.txt').open('ab') as n:
 n.write(b'\nPoly Haven CC0 1.0 - clay_roof_tiles_02 and wood_shutter, https://polyhaven.com/license\n')
 n.write(b'\nMicrosoft Rocketbox Adults 04 and 07, fitted and repacked\n'+Path('cast/Rocketbox.txt').read_bytes())
def pennant(v):
 # Original sunburst in projected bind coordinates keeps seams continuous
 # across all fourteen gores. Reserve a neutral corner for the lines.
 z,x=np.mgrid[-256:256,-256:256]/246.
 r=np.hypot(x,z);a=np.arctan2(z,x)
 u=np.abs(np.sin(7*a));rim=.874+.058*np.cos(14*a)
 dye=np.where((r<rim)[...,None],[38,73,86],[145,63,37])
 gold=(abs(r-rim)<.014)|(abs(r-.958)<.01)|(abs(r-.31)<.012)
 gold|=(r<.23+.31*u**4)|(abs(r-.72-.035*np.cos(28*a))<.009)
 dye=np.where(gold[...,None],[226,173,90],dye)
 gain=.77+.22*u+.035*np.sin(105*r+7*a)+.025*np.sin(731*x)*np.sin(760*z)
 gain-=.22*(u<.047)
 rgb=np.uint8(np.clip(dye*gain[...,None],0,255))
 rgb[:32,:32]=255
 cloth=v[:,5]<.9
 assert cloth.sum()==350
 v[cloth,3:5]=.5+v[cloth][:,[0,2]]/[6.15,4.70]
 v[cloth,5:8]=1
 v[~cloth,3:5]=.03
 buf=io.BytesIO();Image.fromarray(rgb).save(buf,'JPEG',quality=95)
 return buf.getvalue()

def badge(cargo,faces):
 # Embroidered sun on a raised pocket, all vertices follow the bag palette.
 verts=[];idx=[]
 for j in range(5):
  for i in range(32):
   a=i*np.pi/16
   rad=[0,.36,.53+.36*(i%2),.94,1][j]
   x=.035*np.sin(a)*rad;y=.035*np.cos(a)*rad
   col=np.array([[251,202,113],[216,143,53],[255,217,133],[31,64,76],[184,139,77]][j])/255
   verts.append([x,1.095+y,-.315+.003*rad,.25+x,.5+y,*col,1,0,0,-1,16,15,0,0,.81,.19,0,0])
   if j:
    k=len(cargo)+32*j+i;l=k+1 if i<31 else k-31
    idx.extend([k-32,k,l])
    if j>1:idx.extend([k-32,l,l-32])
 return np.vstack([cargo,np.asarray(verts,'<f')]),np.append(faces.flatten(),np.asarray(idx,'<I'))

def pack(*v):return struct.pack('<'+'I'*len(v),*v)
def string(s):return pack(len(s))+s.encode('ascii')
mipped=set()
def texture(data,mask=False,prefix="t"):
 name=prefix+hashlib.sha256(data).hexdigest()[:24]
 if not mask:mipped.add(name)
 (M/name).write_bytes(data)
 return name
white=io.BytesIO();Image.new('RGB',(1,1),'white').save(white,'PNG');white=texture(white.getvalue())
# Periodic wave slopes authored in frequency space. One mipped tile for all water.
def ripples():
 y,x=np.mgrid[0:256,0:256]*(np.pi/128)
 rng=np.random.default_rng(718)
 z=np.zeros_like(x)
 for i in range(43):
  u,v=rng.integers(-11,12),rng.integers(4,51)
  z+=np.cos(u*x+v*y+rng.uniform(0,6.28))/(u*u+v*v)**.68
 channels=[np.roll(z,1,k)-np.roll(z,-1,k) for k in (0,1)]+[z]
 a=np.stack([128+38*val/val.std() for val in channels],2)
 raw=io.BytesIO()
 Image.fromarray(a.clip(0,255).astype('B')).save(raw,'PNG')
 return texture(raw.getvalue())
waterTile=ripples()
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
def occlusion(parts):
 # Directional occlusion baked into the skinned bind mesh. Sample nearby
 # depth extrema in 18 directions, including under the collar and sleeves.
 pieces=[v for _,flag,_,v,_ in parts if flag==0]
 a=np.concatenate(pieces);p=a[:,:3];norm=a[:,9:12]
 strength=np.zeros(len(p));total=np.zeros(len(p))
 radius=112
 for i in range(18):
  h=(i+.5)/9-1;ang=2.39996*i
  d=np.array([np.cos(ang)*np.sqrt(1-h*h),h,np.sin(ang)*np.sqrt(1-h*h)])
  u=np.array([-np.sin(ang),0,np.cos(ang)])
  uv=np.column_stack((p@u,p@np.cross(d,u)))
  uv=np.clip((uv*74+radius).astype(int),1,2*radius-2)
  depth=p@d
  buf=np.full((2*radius)**2,-10.)
  at=uv[:,0]+uv[:,1]*2*radius
  np.maximum.at(buf,at,depth)
  blocked=np.zeros(len(p))
  for j in (0,1,-1,2*radius,-2*radius):
   gap=buf[at+j]-depth
   blocked+=np.clip((gap-.011)*90,0,1)*np.clip(1.25-gap*2,0,1)
  weight=np.maximum(.02,norm@d)
  strength+=blocked*.2*weight;total+=weight
 vis=1-.49*strength/total
 offset=0
 for v in pieces:
  v[:,5:8]*=vis[offset:offset+len(v),None];offset+=len(v)
def parked(name,groups,pose):
 parts=[]
 for (kind,flag,tex),group in groups.items():
  assert not flag
  v=np.concatenate([q[0] for q in group])
  offsets=np.cumsum([0]+[len(q[0]) for q in group])
  idx=np.concatenate([q[1].astype(np.int64)+o for q,o in zip(group,offsets)])
  mat=(pose[v[:,12:16].astype(int)]*v[:,16:20,None,None]).sum(1)
  fixed=v[:,:12].copy()
  fixed[:,:3]=np.einsum('nij,nj->ni',mat,np.c_[v[:,:3],np.ones(len(v))])
  fixed[:,9:12]=np.einsum('nij,nj->ni',mat[:,:,:3],v[:,9:12])
  assert np.isfinite(fixed).all()
  box=np.array([fixed[:,:3].min(0),fixed[:,:3].max(0)],'<f')
  parts.append(pack(kind,0,len(v),len(idx))+string(tex)+box.tobytes()+fixed.tobytes()+idx.astype('<I').tobytes())
 (M/('Park'+name+'.mesh')).write_bytes(pack(0,0,len(parts))+b''.join(parts))
cell_bytes=[0,0,0]
def pack_cell(part):
 kind,flag,n,count,length=struct.unpack_from('<5I',part)
 start=20+length+24
 v=np.frombuffer(part,'<f',n*12,start).reshape(n,12)
 idx=np.frombuffer(part,'<I',count,start+48*n)
 assert idx.max()<n and len(part)==start+48*n+count*4
 _,first,order=np.unique(v.view('V48').ravel(),return_index=True,return_inverse=True)
 new=order.reshape(-1)[idx]
 u=v[first]
 assert len(u)<65536 and np.array_equal(u[new],v[idx])
 assert u[:,5:9].min()>=0 and u[:,5:9].max()<=1
 out=np.zeros((len(u),32),dtype=np.uint8)
 out[:,:20]=np.ascontiguousarray(u[:,:5]).view('u1')
 out[:,20:24]=np.rint(u[:,5:9]*255)
 out[:,24:30]=np.rint(u[:,9:12]*32767).astype('<i2').view('u1')
 assert np.abs(out[:,20:24]/255.-u[:,5:9]).max()<=.001961
 assert np.abs(out[:,24:30].view('<i2')/32767.-u[:,9:12]).max()<=.000016
 cell_bytes[0]+=48*n+4*count;cell_bytes[1]+=32*len(u)+2*count;cell_bytes[2]+=count//3
 return pack(kind,flag,len(u),count)+part[16:start]+out.tobytes()+new.astype('<u2').tobytes()
# Resident continuity mesh. All surviving faces retain their original atlas.
shells=[]
# Assign compact per-cell impostor IDs in placement order. Validate that
# all three card planes have the same surveyed centre as their detail mesh.
groves=[[] for _ in range(400)]
for group,x,y,z,yaw,size in struct.iter_unpack('<B5f',(M/'placements').read_bytes()):
 if group in (10,17,18):
  groves[int((x+1000)//100)+20*int((z+1000)//100)].append([x,-z])
assert max(map(len,groves))<=96
pairedTrees=set()
facades=set()
weaves={}
finishBias={}
def shell(tile,material,k,tex,v,idx):
 if (material=='Architecture' and k==0) or (material=='FortFace' and k==9):
  faces=idx.reshape(-1,3)
  xyz=v[faces,:3]
  # Retain structural faces, not trim or small hardware.
  area=np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1)
  if k!=9:faces=faces[area>.68]
  if not len(faces):return
  v=v[faces.ravel()]
  ids=np.arange(len(v),dtype='<I')
 elif material=='CrownCard' and k==1:
  # Restore a single textured quad per clipped card along its exact axes.
  q=v[idx].reshape(-1,24,12)
  v=q[:,[0,1,20,22]].copy()
  for j in [0,2]:
   left=v[:,j].copy();right=v[:,j+1].copy()
   line=(right[:,:3]-left[:,:3])/(right[:,3]-left[:,3])[:,None]
   for t in [0,1]:
    v[:,j+t,:3]=left[:,:3]+(t-left[:,3])[:,None]*line
    v[:,j+t,3]=t
  ids=(np.arange(len(v))[:,None]*4+[0,1,2,1,3,2]).astype('<I').ravel()
  v=v.reshape(-1,12)
 else:return
 assert np.isfinite(v).all() and 0<=int(tile)<400
 bounds=np.array([v[:,:3].min(0),v[:,:3].max(0)],'<f')
 part=pack(k,int(tile)+1,len(v),len(ids))+string(tex)+bounds.tobytes()+v.tobytes()+ids.tobytes()
 shells.append((int(tile),pack_cell(part)))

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
  if name in ('courier','travel') and 'skin' in node and node.get('name')!='Cord':continue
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
    if name in ('courier','travel'):
     key=mat['name']
     if key in ('Skin','short04','male_casualsuit05','low-poly','eyebrow004'):
      pixels=Path('cast/'+key+('.png' if key in ('short04','eyebrow004') else '.jpg')).read_bytes()
    if name in ('courier','travel') and 'normalTexture' in mat and mat['name'] not in ('short04','eyebrow004','low-poly'):
     normalImage=g['images'][g['textures'][mat['normalTexture']['index']]['source']]
     pixels=textile(pixels,view(normalImage['bufferView']),mat['name']=='Skin')
     # Leave ambient creases on the skin, but do not shadow the eyes twice.
    if name in ('courier','travel') and key=='low-poly':
     eye=Image.open(io.BytesIO(pixels)).convert('RGB')
     for center in ((151,362),(362,153)):
      x,y=center
      crop=eye.crop((x-104,y-104,x+104,y+104)).resize((144,144),Image.Resampling.LANCZOS)
      mask=Image.new('L',crop.size)
      from PIL import ImageDraw
      ImageDraw.Draw(mask).ellipse((6,6,138,138),fill=255)
      eye.paste(crop,(x-72,y-72),mask.filter(ImageFilter.GaussianBlur(3)))
     stream=io.BytesIO();eye.save(stream,'PNG');pixels=stream.getvalue()
    surface=mat.get('name')
    if surface in ('Field.Hide','Field.Bronze','Field.Steel','Field.Oak','Field.Canvas','Field.Bay','Field.Ash'):
     pixels=district.finish(surface)
     if surface in ('Field.Bay','Field.Ash'):
      rise=np.clip((pos[:,1]-pos[:,1].min())/max(.01,np.ptp(pos[:,1])),0,1)
      tint[:,:3]*=(.58+.55*np.sqrt(rise[:,None]))
      tint[:,:3]*=(1+.06*np.sin(pos[:,2:3]*19+pos[:,1:2]*7))
    tex=texture(pixels,name.isdigit() and 'uri' not in src)
    if mat.get('name') in ('short04','eyebrow004'):kind=5
    if name.isdigit() and 'uri' not in src:kind=2
   if name.isdigit() and tex==white and size==4 and np.all(pos[:,1]==0) and np.ptp(pos[:,0])>=99:
    kind=7;tex=waterTile
   if mat.get('name')=='FortFace':kind=9
   if name=='gear8':kind=3
   flag={'Crescent':1,'Reed':2,'Bell':3,'Arc':4,'Cord':4,'AshFlight':5}.get(node.get('name'),0)
   if node.get('name')=='Bell' and name in ('courier','travel'):
    # Preserve the exact skinned hand contact band and socket origin.
    pos=pos.copy()
    crown=np.clip((pos[:,1]-.29)/.115,0,1)
    pos[:,[0,2]]*=1+.69*crown[:,None]
    pos[:,1]+=.47*np.maximum(0,pos[:,1]-.116)
    tint[:,:3]*=.9-.24*crown[:,None]
   if name=='Tusker':
    if mat['name'] in ('Field.Canvas','Field.Auburn'):continue
    if mat['name']=='Field.Ivory' and pos[:,2].min()<0:
     keep=idx.reshape(-1,3);idx=keep[(pos[keep,2]>.8).all(1)].ravel()
    if mat['name']=='Field.Ash':
     pos=acting.tusker(pos,tint)
     depth=np.clip((pos[:,1]-.48)/1.9,0,1)
     tint[:,:3]*=(.58+.18*depth[:,None])*[.93,.99,1.04]
   if name in ('Mare','Rath'):
    if mat['name'] in ('Field.Canvas','Field.Ivory','Field.Auburn'):continue
    pos,normal,tint=equine.fit(pos,normal,tint,mat['name'],idx)
   parts=[pos,uv,tint,normal]
   if count:
    if 'skin' in node:
     rows=slice(None)
     parts+=[read(a['JOINTS_0'])[rows],read(a['WEIGHTS_0'])[rows]]
    else:parts+=[np.tile([len(joints)+extra.index(ni),0,0,0,1,0,0,0],(size,1))]
   v=np.column_stack(parts).astype('<f')
   assert np.isfinite(v).all() and idx.max()<size and len(idx)%3==0,(name,node.get("name"),size,idx.shape)
   if name.isdigit() and mat.get("name")=="Architecture":facades.add(tex)
   # Dielectric rock, gate, boat timbers, crate, table, barrel and pottery.
   if name in ('prop0','prop2','prop5','prop6','prop7','prop9','Skiff') and kind==0 and tex!=white:facades.add(tex)
   if tex in facades and name in ('prop0','prop2','prop5','prop6','prop7','prop9','Skiff'):
    # Artistic matte stone, waxed timber and glazed ceramic. Linear perceptual roughness.
    finishBias[tex]={'prop0':.04,'prop2':-.09,'prop5':-.04,'prop6':-.06,'prop7':-.21,'prop9':.13,'Skiff':-.035}[name]
   if name.isdigit():shell(name,mat.get("name"),kind,tex,v,idx)
   if name.isdigit() and mat.get('name')=='CrownCard':
    tile=int(name)
    cards=v.reshape(-1,3,24,12)
    assert len(cards)==len(groves[tile]) and tile not in pairedTrees
    # Interpolate each card edge back to its vertical centreline.
    a,b=cards[:,:,0],cards[:,:,1]
    ratio=(.5-a[:,:,3])/(b[:,:,3]-a[:,:,3])
    mid=(a+ratio[:,:,None]*(b-a))[:,:,[0,2]]
    assert np.max(abs(mid-np.asarray(groves[tile])[:,None]))<.002
    pairedTrees.add(tile)
    flag=26
    cards[:,:,:,8]=np.arange(len(cards))[:,None,None]/255
   batches.append((kind,flag,tex,v,idx));total+=len(idx)//3
 if name in ('Mare','Rath','Tusker'):
  if name!='Tusker':
   locks,hair=equine.mane()
   batches.append((0,0,white,locks,hair));total+=len(hair)//3
  cloth,faces,dyed=equine.drape() if name=='Tusker' else equine.blanket()
  cloth_key=texture(dyed)
  weaves[cloth_key]='drape' if name=='Tusker' else 'quilt'
  batches.append((0,0,cloth_key,cloth,faces));total+=len(faces)//3
 if name=='Aura':
  # Soft additive falloff in a small annulus around the pulse. No screen copy.
  v=np.zeros((48*3,12),'<f');ids=[]
  for i in range(48):
   a=i*np.pi/24
   for j,r in enumerate((.70,.96,1.22)):
    k=i*3+j
    v[k]=[r*np.sin(a),.17,r*np.cos(a),j*.5,0,1,1,1,1,0,1,0]
    if j<2:
     n=(k+3)%144
     ids.extend([k,n,k+1,n,n+1,k+1])
  # Blur the isolated emissive band once at authoring time.
  strip=Image.new('L',(128,1));strip.paste(255,(60,0,68,1))
  bloom=Image.blend(strip.filter(ImageFilter.GaussianBlur(3)),strip.filter(ImageFilter.GaussianBlur(14)),.54)
  buf=io.BytesIO();bloom.convert('RGB').save(buf,'PNG')
  batches.append((8,0,texture(buf.getvalue()),v,np.array(ids)))
 if name in ('courier','travel'):
  assert nodes[joints[16]]['name']=='spine02'
  skinStart=len(batches)
  with np.load('cast/traveller.npz') as fitted:
   for surface in ('body','head','opacity'):
    v=fitted[surface];indices=fitted[surface+'i']
    assert np.isfinite(v).all() and indices.max()<len(v) and np.allclose(v[:,16:].sum(1),1)
    img=apparel.courier(surface,v,Image.open('cast/m006_'+surface+'.webp'))
    if surface=='head':
     assert nodes[joints[73]]['name']=='head'
     v,indices=apparel.locks(v,indices,img)
     assert indices.max()<len(v) and np.isfinite(v).all()
    if surface=='body':img=apparel.trail_atlas(v,indices,img)
    buf=io.BytesIO();img.save(buf,'PNG')
    batches.append((int(surface=='opacity'),0,texture(buf.getvalue()),v,indices))
    total+=len(indices)//3
  for item in (9,10):
   prop,faces=relics.relic(item)
   batches.append((0,item+1,white,prop,faces));total+=len(faces)//3
   if name=='travel':
    looseProp=prop[:,:12].copy()
    bounds=np.array([looseProp[:,:3].min(0),looseProp[:,:3].max(0)],'<f')
    (M/('gear%d.mesh'%item)).write_bytes(pack(0,0,1)+pack(0,0,len(prop),len(faces))+string(white)+bounds.tobytes()+looseProp.tobytes()+faces.tobytes())
  cargo,faces,fabric=apparel.bag()
  cargo,faces=badge(cargo,faces)
  pack_key=texture(fabric)
  weaves[pack_key]='pack'
  batches.append((0,0,pack_key,cargo,faces));total+=len(faces)//3
  occlusion(batches)
  body=np.concatenate([v for _,flag,_,v,_ in batches if not flag])
  sole=body[body[:,1]<.19]
  assert len(sole)>12
  toes=np.column_stack((sole[:,:3],np.ones(len(sole))))
  bones=sole[:,12:16].astype(int)
  def floor_y(pose):
   return np.min(((pose[bones,1]*toes[:,None,:]).sum(2)*sole[:,16:20]).sum(1))
  if name=='travel':
   # Tag after solving contacts so player motion and footprint remain identical.
   for j in range(skinStart,skinStart+3):
    kind,_,tex,v,idx=batches[j]
    batches[j]=(kind,100,tex,v,idx)
   with np.load('cast/adult.npz') as other:
    for surface in ('body','head','opacity'):
     v=other[surface];indices=other[surface+'i']
     v[:,1]-=.046*np.clip((v[:,1]-1.434)/.124,0,1)
     assert np.isfinite(v).all() and indices.max()<len(v) and np.allclose(v[:,16:].sum(1),1)
     img=Image.open('cast/m013_'+surface+'.webp')
     img.thumbnail((1024,1024),Image.Resampling.LANCZOS)
     buf=io.BytesIO();img.save(buf,'PNG')
     batches.append((int(surface=='opacity'),101,texture(buf.getvalue(),prefix="rival_"),v,indices))
     total+=len(indices)//3
  guards,faces=apparel.mantle()
  batches.append((0,102,white,guards,faces));total+=len(faces)//3
 far=[]
 groups={}
 for kind,flag,tex,v,idx in batches:groups.setdefault((kind,flag,tex),[]).append((v,idx))
 batches=[]
 for (kind,flag,tex),parts in groups.items():
  v=np.concatenate([q[0] for q in parts])
  if name=="Silk":tex=texture(pennant(v))
  offsets=np.cumsum([0]+[len(q[0]) for q in parts])
  idx=np.concatenate([q[1].astype(np.int64)+o for q,o in zip(parts,offsets)])
  if kind==2:
   # Bits describe whole-cell layers that contribute any colour.
   mask=Image.open(M/tex)
   x=np.rint((1000+v[:,0])*.25).astype(int)
   y=np.rint((1000-v[:,2])*.25).astype(int)
   uv=np.clip(np.rint(v[:,3:5]*25),0,25).astype(int)
   layers=np.asarray(mask.convert('RGB').resize((26,26),Image.Resampling.BILINEAR))[uv[:,1],uv[:,0]]
   normal=v[:,9:12]/np.maximum(.001,np.linalg.norm(v[:,9:12],axis=1)[:,None])
   sun=.78+.42*np.maximum(0,normal@[-.64,.67,.38])+.075*normal[:,1]
   light=v[:,5:8]*sun[:,None]*[1.025,.992,.961]*layers[:,2:3]*1.13
   cover[y,x,2:]=layers[:,:2]
   cover[y,x+501,:3]=np.clip(np.rint(light*.5),0,255).astype(np.uint8)
   cover[y,x+501,3]=np.clip(np.rint(normal[:,1]*255),0,255).astype(np.uint8)
   covered[y,x]=True
   flag=int(v[:,1].min()<2.1)+2*int(v[:,10].min()<.98)+4*int(mask.getextrema()[1][1]>0)+8*int(mask.getextrema()[0][1]>0)
  if name.isdigit() and kind in (0,9):overhead.collect(v,idx,M/'basin')
  if name.isdigit() and kind in (0,1) and len(idx)>(3900 if kind==0 else 1600):
   # Split large shared building batches by spatial cluster. Keep crossing
   # triangles intact and use their actual bounds for conservative rejection.
   faces=idx.reshape(-1,3)
   centers=v[faces,:3].mean(1)
   span=24 if kind==0 else 44
   cells=np.floor(centers[:,0]/span)*4096+np.floor(centers[:,2]/span)
   for key in np.unique(cells):
    pts=v[faces[cells==key].ravel()]
    unique,order=np.unique(pts.view('V48').ravel(),return_inverse=True)
    verts=unique.view('<f').reshape(-1,12)
    bounds=np.array([verts[:,:3].min(0),verts[:,:3].max(0)],'<f')
    batches.append((kind,pack(kind,flag,len(verts),order.size)+string(tex)+bounds.tobytes()+verts.tobytes()+order.astype('<I').tobytes()))
   continue
  box=np.array([v[:,:3].min(0),v[:,:3].max(0)],'<f')
  if name in ('Scout','Runner','Elder'):
   # Preserve a representative sample including all of its skin weights per voxel.
   dominant=np.take_along_axis(v[:,12:16],v[:,16:].argmax(1)[:,None],1)
   key=np.column_stack((np.rint(v[:,:3]/.044),dominant))
   _,first,remap=np.unique(key,axis=0,return_index=True,return_inverse=True)
   small=v[first].copy()
   tri=remap.reshape(-1)[idx].reshape(-1,3)
   tri=tri[(tri[:,0]!=tri[:,1])&(tri[:,1]!=tri[:,2])&(tri[:,0]!=tri[:,2])]
   _,unique=np.unique(np.sort(tri,axis=1),axis=0,return_index=True)
   tri=tri[np.sort(unique)].astype('<I')
   if tri.size:
    assert tri.max()<len(small) and np.isfinite(small).all()
    assert np.allclose(small[:,16:].sum(1),1) and np.max(small[:,12:16])<11
    far.append((len(tri),pack(kind,flag,len(small),tri.size)+string(tex)+box.tobytes()+small.tobytes()+tri.tobytes()))
  if name=='travel' and flag==5:
   free=v[:,:12].copy();free[:,1]-=.3675
   bounds=np.array([free[:,:3].min(0),free[:,:3].max(0)],'<f')
   loose.append(pack(kind,0,len(v),len(idx))+string(tex)+bounds.tobytes()+free.tobytes()+idx.astype('<I').tobytes())
  if name in ('travel','courier') and flag==4 and np.any(v[:,12]==66):
   contact=v[v[:,12]==66,:3].mean(0)
   assert np.linalg.norm(contact-[-.5077314,.9932997,.27278182])<.0001
  # Keep the pickup and held object visually identical by sharing the same UV and mesh.
  if name=='travel' and 1<=flag<=4 and np.all(v[:,12]>=75):
   pickup=v[:,:12].copy()
   pickup[:,1]+={1:.14,2:.96,3:.161,4:.742}[flag]
   bounds=np.array([pickup[:,:3].min(0),pickup[:,:3].max(0)],'<f')
   drops[flag-1].append(pack(kind,0,len(v),len(idx))+string(tex)+bounds.tobytes()+pickup.tobytes()+idx.astype('<I').tobytes())
  batches.append((kind,pack(kind,flag,len(v),len(idx))+string(tex)+box.tobytes()+v.tobytes()+idx.astype('<I').tobytes()))
 clips=[];stances={}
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
   step=human and anim["name"] in gait.cycles
   frames=41 if step else max(2,round(duration*24)+1)
   mounted=name in ('Mare','Rath','Tusker') and not anim['name'].endswith('Rest')
   if mounted:frames=33
   keys=[]
   for time in np.linspace(0,duration,frames):
    cache={};phase=time/duration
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
     if human and anim['name']=='BowDraw':
      # Ease into a brief readable silhouette and keep the release frame fixed.
      local=duration*np.interp(phase,[0,.18,.45,.58,32/49,.74,.89,1],
                                     [0,.20,.52,.627,32/49,.782,.925,1])
     if run:
      bone=nodes[i].get('name','')
      local=duration*(1+phase*16)/17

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
      if name in ('Mare','Rath','Tusker'):
       acting.animal(anim['name'],bone,phase,world)
      if human and bone=='root' and run:
       flight=max(0,(phase%.5-.265)/.235)
       world[1,3]+=.063*np.sin(flight*np.pi)
      if human and bone in ('spine04','neck01'):
       # Torso offset propagates through both arms, fingers and item sockets.
       yaw=beat+(.085*np.sin(phase*2*np.pi) if run else 0)
       if anim['name'] in ('ArcHold','BowDraw'):yaw-=.31
       tilt=.33*beat+(-.10 if run else 0)
       if bone=='neck01':yaw*=-.7;tilt*=-.72
       s,c=np.sin(yaw),np.cos(yaw);a,b=np.sin(tilt),np.cos(tilt)
       world[:3,:3]=np.array([[c,s*a,s*b],[0,b,-a],[-s,c*a,c*b]])@world[:3,:3]
       if anim['name'] in acting.beats:
        pitch,roll=acting.lean(anim['name'],phase)
        if bone=='neck01':pitch*=-.62;roll*=-.74
        acting.pivot(world,pitch,roll)
      # Offset swing timing at the shoulder, keeping the authored wrist,
      # finger and carried-object transforms in the same parent space.
      if human and bone in ('shoulder01.L','shoulder01.R') and anim['name'] in ('Run','Walk','Idle'):
       side=1 if bone.endswith('.L') else -1
       pulse=np.sin(phase*2*np.pi-.37)
       bank=side*(.058 if run else .027)+.011*pulse
       a,b=np.sin(bank),np.cos(bank)
       world[:3,:3]=np.array([[b,-a,0],[a,b,0],[0,0,1]])@world[:3,:3]
      if human and bone=='head' and anim['name']=='Idle':
       nod=.034*np.sin(phase*2*np.pi);a,b=np.sin(nod),np.cos(nod)
       world[:3,:3]=np.array([[b,0,a],[0,1,0],[-a,0,b]])@world[:3,:3]
      cache[i]=world
     return cache[i]
    pose=np.array([joint(j)@inv[k] for k,j in enumerate(joints)]+[joint(j) for j in extra],dtype='<f')[:,:3,:]
    if step:
     assert [nodes[j]['name'] for j in extra]==['Arc','Bell','Reed','Crescent','AshFlight']
     gait.transfer(pose,inv,[nodes[j]['name'] for j in joints],anim['name'],len(keys))
     lift=.054*max(0.,np.sin(4*np.pi*(phase-.20))) if run else 0.
     pose[:,1,3]+=lift-floor_y(pose)
     # A source ball joint can roll independently of the ankle. The target
     # has one rigid shoe. Correct the lower chain against both source soles.
     feet=gait.cycles[anim['name']][len(keys)%40][:2]
     heights=np.array([min(side[2][1]-.09,side[3][1]) for side in feet])
     heights=np.clip((heights-heights.min())*.86,0,.34)+lift
     for side,ankle in enumerate((6,12)):
      subset=(sole[:,0]>0) if side==0 else (sole[:,0]<0)
      cur=np.min(((pose[bones[subset],1]*toes[subset,None,:]).sum(2)*sole[subset,16:20]).sum(1))
      adjust=heights[side]-cur
      pose[ankle-3:ankle+1,1,3]+=adjust*np.array([.2,.46,.78,1])
     pose[:,1,3]+=lift-floor_y(pose)
     assert abs(floor_y(pose)-lift)<.001
    if human and anim['name']=='BowDraw':
     # Reconstruct the visual socket from the animated Cord ring and Arc.
     assert nodes[extra[-1]]['name']=='AshFlight' and count==80
     base=pose[66]@np.r_[contact,1.]
     guide=pose[75,:,3]-base
     assert np.linalg.norm(guide)>.07
     axis=guide/np.linalg.norm(guide)
     across=np.cross(axis,[0.,1.,0.]);across/=np.linalg.norm(across)
     pose[79]=np.column_stack([across,axis,np.cross(across,axis),base])
    # Simulation already supplies vertical travel. Keep the lower shoe at
    # the animated local origin, including the compression and takeoff keys.
    if human and anim['name'] in ('JumpLand','Crouch','Equip','Guard','Interact','CrescentArc','ReedReach','BellRise','BowDraw','ArcHold'):
     pose[:,1,3]-=floor_y(pose)
     assert abs(floor_y(pose))<.001
    if name=='travel' and anim['name'] in ('Idle','Walk','Run','Crouch'):
     row=['Idle','Walk','Run','Crouch'].index(anim['name'])
     if len(keys)==round(.125*len(shadows[row])*(frames-1)) and len(shadows[row])<8:
      xyzw=np.column_stack((body[:,:3],np.ones(len(body))))
      bones4=pose[body[:,12:16].astype(int)]
      shadows[row].append(((bones4*xyzw[:,None,None,:]).sum(3)*body[:,16:20,None]).sum(1))
    if mounted and name=='Rath':
     # Periodic wheel pose (original axle rotation did not close).
     assert nodes[joints[21]]['name']=='Axle'
     pivot=np.linalg.inv(inv[21])[:,3]
     c,s=np.cos(phase*2*np.pi),np.sin(phase*2*np.pi)
     pose[21,:,:3]=[[1,0,0],[0,c,-s],[0,s,c]]
     pose[21,:,3]=pivot[:3]-pose[21,:,:3]@pivot[:3]
    if mounted:equine.contacts(pose,inv,phase,anim['name'].endswith('Trot'),name=='Tusker')
    if name in ('Mare','Rath'):
     # Delayed tail sweep around the posed dock. Closed loop, no root motion.
     assert nodes[joints[4]]['name']=='Tail'
     phase=2*np.pi*time/duration
     angle=(.09 if anim['name'].endswith('Rest') else .16)*np.sin(phase-.54)
     c,s=np.cos(angle),np.sin(angle)
     pivot=np.linalg.inv(inv[4])[:,3]
     anchor=pose[4]@pivot
     pose[4]=np.array([[c,-s,0],[s,c,0],[0,0,1]])@pose[4]
     pose[4,:,3]+=anchor-pose[4]@pivot
    assert np.isfinite(pose).all();keys.append(pose.tobytes())
   if name in ('Mare','Rath','Tusker') and anim['name'].endswith('Rest'):
    parked(name,groups,np.frombuffer(keys[0],'<f').reshape(count,3,4))
   if human and anim["name"] in ("Walk","Run"):keys=gait.support(keys,sole,anim["name"])
   if human and anim['name'] in ('Crouch','Walk'):
    stances[anim['name']]=np.frombuffer(b''.join(keys),'<f').reshape(frames,count,3,4)
   clips.append(string(anim['name'])+pack(frames)+b''.join(keys))
   if human and anim['name']=='Walk':
    lateral=gait.side_step(keys,inv,[nodes[j]['name'] for j in joints],sole)
    clips.append(string('SideStep')+pack(frames)+lateral.tobytes())
   if human and anim['name'] in ('Walk','Run'):
    for direction,label in ((1,'Right'),(-1,'Left')):
     turn=gait.side_step(keys,inv,[nodes[j]['name'] for j in joints],sole,direction,anim['name']=='Run')
     clips.append(string(label+anim['name'])+pack(frames)+turn.tobytes())
   if human and anim['name']=='Seated':
    clips.append(string('Saddle')+pack(frames)+equine.saddle(keys,inv).tobytes())
   if human and anim['name'] in ('CrescentArc','BellRise','BowDraw','ReedReach'):
    # Secondary performance curves, preserving hand and socket transforms together.
    source=anim['name']
    take=np.frombuffer(b''.join(keys),'<f').reshape(frames,count,3,4).copy()
    axis,span={'CrescentArc':(2,-.54),'BellRise':(0,.44),'BowDraw':(2,.22),'ReedReach':(2,.38)}[source]
    for j,q in enumerate(take):
     t=j/(frames-1)
     angle=span*np.sin(np.pi*t)**2*np.cos((t-.4)*np.pi*2)
     c,s=np.cos(angle),np.sin(angle)
     r=np.eye(3);a,b=(axis+1)%3,(axis+2)%3
     r[a,a]=r[b,b]=c;r[a,b]=-s;r[b,a]=s
     pivot=np.array([0,1.,0])
     q[14:,:,3]=(q[14:,:,3]-pivot)@r.T+pivot
     q[14:,:,:3]=r@q[14:,:,:3]
    clips.append(string('FreeHands' if source=='ReedReach' else 'Alt'+source)+pack(frames)+take.tobytes())
   if human and anim['name']=='ReedReach':
    # Original one-shot release variation, inheriting the hand socket hierarchy.
    take=np.frombuffer(b''.join(keys),'<f').reshape(frames,count,3,4).copy()
    pivot=np.linalg.inv(inv[45])[:3,3]
    group=list(range(45,70))+[76,77,78]
    for j,q in enumerate(take):
     beat=np.interp(j/(frames-1),[0,.21,.36,.65,1],[0,-.57,.44,.19,0])
     c,s=np.cos(beat),np.sin(beat)
     r=np.array([[c,-s,0],[s,c,0],[0,0,1]])
     center=q[45]@np.r_[pivot,1]
     q[group,:,3]=(q[group,:,3]-center)@r.T+center
     q[group,:,:3]=r@q[group,:,:3]
    clips.append(string('Cast')+pack(frames)+take.tobytes())
    clips.append(string('Halo')+pack(frames)+relics.act(take,'Halo').tobytes())
   if human and anim['name'] in ('CrescentArc','BellRise'):
    mode='Orbit' if anim['name']=='CrescentArc' else 'Eclipse'
    clips.append(string(mode)+pack(frames)+relics.act(take,mode).tobytes())
    if mode=='Orbit':
     base=np.frombuffer(b''.join(keys),'<f').reshape(frames,count,3,4)
     clips.append(string('Crest')+pack(frames)+relics.act(base,'Crest').tobytes())
 if stances:
  walk=stances['Walk']
  low=stances['Crouch']
  rest=(low[(len(low)-1)//2]+low[len(low)//2])*.5
  poses=np.repeat(rest[None],len(walk),0)
  poses[:,1:13]=rest[1:13]*.56+walk[:,1:13]*.44
  # Retain the bent stance, recover lost horizontal support travel gradually
  # along each leg. The pelvis and all item sockets remain in the low pose.
  for side,ankle in enumerate((6,12)):
   v=sole[(sole[:,0]*(1-2*side)>0)&(sole[:,1]<.17)]
   def skin(q):
    return ((q[:,v[:,12:16].astype(int)]*np.c_[v[:,:3],np.ones(len(v))][None,:,None,None,:]).sum(4)*v[None,:,16:20,None]).sum(2)
   target=skin(walk)[:,:,2].mean(1)
   def residual():
    z=skin(poses)[:,:,2].mean(1)
    return (target-target.mean())-(z-z.mean())
   before=residual()
   poses[:,ankle-3:ankle+1,2,3]+=before[:,None]*[.18,.48,.85,1.05]
   after=residual()
   print('Low support',name,side,'peak residual m',abs(before).max(),abs(after).max())
   assert abs(after).max()<.01 and abs(before).max()<.23
  for frame in poses:frame[:,1,3]-=floor_y(frame)
  assert np.isfinite(poses).all() and np.allclose(poses[0],poses[-1])
  clips.append(string('LowWalk')+pack(len(poses))+poses.tobytes())
 if far:
  reduced=sum(n for n,_ in far)
  assert count==11 and 120<reduced<total*.8
  (M/('Far'+name+'.mesh')).write_bytes(pack(count,len(clips),len(far))+b''.join(clips)+b''.join(b for _,b in far))
  print('LOD',name,total,reduced)
 if name.isdigit():batches=[(k,pack_cell(b)) for k,b in batches]
 if count:print(name,count,len(clips),total)
 (M/(name+'.mesh')).write_bytes(pack(count,len(clips),len(batches))+b''.join(clips)+b''.join(p[1] for p in sorted(batches,key=lambda p:p[0] in (1,5))))
shadows=[[] for _ in range(4)]
drops=[[] for _ in range(4)]
loose=[]
# Share the exact height lattice with the resident preview. Bake the
# streamed lighting and blend weights once per grid vertex, never per frame.
cover=np.zeros((501,1002,4),np.uint8)
cover[:,:501,:2]=np.frombuffer((M/'basin').read_bytes(),np.uint8,count=501*501*7,offset=4).reshape(501,501,7)[:,:,:2]
covered=np.zeros((501,501),bool)
for f in sorted(A.glob('*.glb')):model(f)
overhead.write(M)
assert pairedTrees=={i for i,x in enumerate(groves) if x}
print("Matched crown centres",sum(map(len,groves)))
assert covered.sum()>120000,covered.sum()
(M/'cover-field').write_bytes(cover.tobytes())
print('Preview land vertices',covered.sum())
body=b''.join(b for _,b in sorted(shells,key=lambda p:p[0]))
print("Continuity mesh",len(shells),len(body))
assert shells and len(body)<12000000
assert {struct.unpack_from("<I",part)[0] for tile,part in shells}=={0,1,9}
assert all(struct.unpack_from("<I",part,4)[0]==tile+1 for tile,part in shells)
(M/'Continuity.mesh').write_bytes(pack(0,0,len(shells))+body)
assert loose
(M/'Ash.mesh').write_bytes(pack(0,0,len(loose))+b''.join(loose))
print('Cell stream old, new, triangles',cell_bytes)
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
# Four banks of 8 motion samples by 16 headings, projected in game light.
atlas=Image.new('L',(16*64,32*64))
for bank,frames in enumerate(shadows):
 assert len(frames)==8
 for i,p in enumerate(frames):
  for k in range(16):
   t=k*np.pi/8;c,s=np.cos(t),np.sin(t)
   x,y,z=p.T
   u=np.rint(32+16*(c*x-s*z+.94*y-.78)).astype(int)
   v=np.rint(32+16*(s*x+c*z-.56*y+.46)).astype(int)
   img=np.zeros((64,64),np.uint8)
   img[v.clip(2,61),u.clip(2,61)]=112
   cast=Image.fromarray(img).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(.77))
   atlas.paste(cast,(64*k,64*(bank*8+i)))
buf=io.BytesIO();atlas.save(buf,'PNG')
quad=np.array([[x*4-1.22,0,z*4-2.46,x,z,1,1,1,1,0,1,0] for z in (0,1) for x in (0,1)],'<f')
(M/'shade.mesh').write_bytes(pack(0,0,1,6,0,4,6)+string(texture(buf.getvalue()))+bytes(24)+quad.tobytes()+pack(0,1,2,1,3,2))
# Never premultiply packed material data by roughness.
stone=Path("cast/wall_nx_ny_ao_r.png").read_bytes()
assert hashlib.sha256(stone).hexdigest()=="d13c3bc6c1f9ece11d0c3b6b34eb0b61e81fc7b23e0d711bbc077be7690bf95a"
channels=Image.open(io.BytesIO(stone)).split()
with (M/"fortSurface").open("wb") as out:
 out.write(pack(512,512))
 for level in range(10):
  edge=512>>level
  out.write(Image.merge("RGBA",[a.resize((edge,edge),Image.Resampling.BILINEAR) for a in channels]).tobytes())
assert (M/"fortSurface").stat().st_size==1398108
# Art-directed dielectric detail from existing licensed architecture. Luminance
# relief is an estimate, never substitute it for a measured normal scan.
assert 10<=len(facades)<=13
assert set(weaves.values())=={'pack','quilt','drape'}
facades.update(weaves)
(M/'relief-list').write_text(' '.join(sorted(facades)),encoding='ascii')
for key in sorted(facades):
 with Image.open(M/key) as source:
  grey=source.convert("L").resize((256,256),Image.Resampling.LANCZOS)
 h=np.asarray(grey,dtype=np.float32)/255
 band=h-np.asarray(grey.filter(ImageFilter.GaussianBlur(3)),dtype=np.float32)/255
 x=(np.roll(h,1,1)-np.roll(h,-1,1))*.68
 y=(np.roll(h,1,0)-np.roll(h,-1,0))*.68
 scale=np.sqrt(1+x*x+y*y)
 data=np.stack([.5+.5*x/scale,.5+.5*y/scale,np.clip(.965+band*.65,.69,1),np.clip(.79+finishBias.get(key,0)+abs(band)*.42-.17*h,.38,.97)],axis=2)
 if key in weaves:
  # Rough waxed duck and smoother leather occupy separate halves.
  v,u=np.mgrid[:256,:256]
  if weaves[key]=='pack':
   strap=u>=128
   grain=.034*np.cos(u*np.pi/2)*np.sin(v*np.pi/3)
   h=band*.54+np.where(strap,.27*grain,grain)
   roughness=np.where(strap,.49,.84)+.25*band
  elif weaves[key]=='drape':
   edge=np.minimum.reduce([2*u,511-2*u,v,255-v])
   h=.43*band+.024*np.sin(u*np.pi/2)*np.sin(v*np.pi/3)
   roughness=np.where(edge>30,.84,.65)+band*.15
  else:
   # Match the stitched diamond repeat in the 512x256 saddle albedo.
   seam=np.minimum(abs((2*u+v)%26-13),abs((2*u-v)%26-13))
   stitch=np.minimum.reduce([2*u,511-2*u,v,255-v])
   h=.12*np.tanh(seam*.51)*(stitch>30)+band*.28
   roughness=np.where(stitch>30,.83,.59)+.12*band
  dx=np.roll(h,1,1)-np.roll(h,-1,1)
  dy=(np.roll(h,1,0)-np.roll(h,-1,0))*.65
  length=np.sqrt(1+dx*dx+dy*dy)
  data=np.stack([.5+.5*dx/length,.5+.5*dy/length,np.clip(.97+band*.32,.82,1),np.clip(roughness,.39,.96)],axis=2)
  assert np.isfinite(data).all() and np.ptp(data[:,:,3])>.17
 levels=Image.fromarray(np.rint(data*255).astype('B')).split()
 with (M/('relief-'+key)).open('wb') as out:
  out.write(pack(256,256))
  for level in range(9):
   edge=256>>level
   out.write(Image.merge('RGBA',[ch.resize((edge,edge),Image.Resampling.BILINEAR) for ch in levels]).tobytes())
 assert (M/('relief-'+key)).stat().st_size==349532
print("Architectural relief maps",len(facades))
# Offline mip filtering, RGBA8 transfer levels. Ground masks remain compact PNGs.
# Original artistic roughness response over the licensed albedos. These are
# estimates, not measured scan channels. Keep colour mip filtering independent.
rough={'grass_ground':.82,'brown_mud_03':.68,'grass_path_2':.79,'rocky_terrain_02':.62,'ganges_river_pebbles':.44}
for key in sorted(mipped|{'grass_ground','brown_mud_03','grass_path_2','rocky_terrain_02','ganges_river_pebbles'}):
 im=Image.open(M/key).convert('RGBA')
 if key in rough:
  lum=im.convert('L')
  delta=np.asarray(lum,dtype=float)-np.asarray(lum.filter(ImageFilter.GaussianBlur(3)))
  values=np.clip(rough[key]+.0028*np.abs(delta)-.0009*(np.asarray(lum,dtype=float)-130),.32,.98)
  alpha=Image.fromarray(np.rint(255*values).astype('B'))
  assert np.ptp(np.asarray(alpha))>10
  im=im.convert('RGB')
 with (M/key).open('wb') as out:
  out.write(pack(*im.size))
  while True:
   if key in rough:
    packed=im.copy();packed.putalpha(alpha);out.write(packed.tobytes())
   else:out.write(im.tobytes())
   if max(im.size)==1:break
   im=im.resize(tuple(max(1,n//2) for n in im.size),Image.Resampling.LANCZOS)
   if key in rough:alpha=alpha.resize(im.size,Image.Resampling.LANCZOS)
print('Mobile bytes',sum(f.stat().st_size for f in M.iterdir()))
