"""Offline glTF indices, finite attributes, normals, weights and bounds checks."""
from pathlib import Path
import numpy as np,struct,json
total=0;peak=0
for path in Path("assets").glob("*.glb"):
 raw=path.read_bytes()
 magic,version,length,n,tag=struct.unpack_from('<4sIII4s',raw)
 assert magic==b'glTF' and tag==b'JSON' and version==2 and length==len(raw)
 g=json.loads(raw[20:20+n]);data=raw[28+n:]
 assert all('uri' not in x for x in g['buffers'])
 for image in g.get('images',[]):
  if 'uri' in image:
   import hashlib
   uri=image['uri']
   assert Path(uri).name==uri
   payload=(path.parent/uri).read_bytes()
   assert uri=='tex-'+hashlib.sha256(payload).hexdigest()+('.png' if image['mimeType']=='image/png' else '.ktx2')
 def get(i):
  acc=g['accessors'][i];v=g['bufferViews'][acc['bufferView']]
  s=v['byteOffset'];a=np.frombuffer(data[s:s+v['byteLength']],{5126:'<f',5123:'<H',5121:'B',5125:'<I'}[acc['componentType']])
  assert np.isfinite(a).all() and s%4==0
  return a.reshape(acc['count'],-1)
 for mesh in g['meshes']:
  for prim in mesh['primitives']:
   at=prim['attributes'];v=get(at['POSITION']);idx=get(prim['indices'])
   assert idx.max()<len(v) and len(idx)%3==0
   assert np.abs(np.linalg.norm(get(at['NORMAL']),axis=1)-1).max()<.001
   if 'WEIGHTS_0' in at:
    assert np.allclose(get(at['WEIGHTS_0']).sum(axis=1),1)
    assert get(at['JOINTS_0']).max()<len(g['skins'][0]['joints'])
   total+=len(idx)//3
 peak=max(peak,len(raw))
assert all(Path(f'assets/{i}.glb').exists() for i in range(400))
print("GLB verified",total,"triangles, largest packed cell or object",peak)
prelit=0
textures={}
for path in Path('assets').glob('*.glb'):
 raw=path.read_bytes()
 g=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])
 for image in g.get('images',[]):
  if 'uri' in image:
   key=image['uri'];textures[key]=textures.get(key,0)+1
 if path.stem.isdigit():
  key=b'"extensions":{"KHR_materials_unlit":{}}'
  header=raw[20:20+struct.unpack_from('<I',raw,12)[0]]
  compare=header.replace(key,b'"extras"    :{"KHR_materials_unlit":{}}')
  assert len(compare)==len(header)
  assert not any("KHR_materials_unlit" in m.get("extensions",{}) for m in json.loads(compare)['materials'])
  prelit+=header.count(key)
 if path.stem in ('travel','courier'):
  print('Geometry',path.stem,'primitives',sum(len(m['primitives']) for m in g['meshes']),'body triangles',sum(g['accessors'][p['indices']]['count']//3 for m in g['meshes'][7:] for p in m['primitives']))
  assert len(g['skins'][0]['joints'])==75
  assert len(g['animations'])==18
  assert {'Idle','Walk','Run','Seated','JumpLand','Crouch','CrescentArc','ReedReach','BellRise','BowDraw'} <= {a['name'] for a in g['animations']}
  assert {'Crescent','Reed','Bell','Arc'} <= {n['name'] for n in g['nodes'] if 'mesh' in n}
assert Path('assets/courier.glb').is_file() and textures
print('Shared texture count',len(textures),'bytes',sum(Path('assets',k).stat().st_size for k in textures),'redundant bytes avoided',sum(Path('assets',k).stat().st_size*(n-1) for k,n in textures.items()))
assert prelit>100
print('Prelit material slots',prelit)
