"""Blender 4.3, run from the Unity project. Read the packed Dhara master.
Write a separate coastal master to temp and emit the offline district pack."""
import bpy as b,struct,math,os,tempfile,json,zlib,numpy as np
from pathlib import Path
from math import sin,cos,pi,hypot
from collections import defaultdict
s=b.context.scene
master=Path(b.data.filepath)
assert master.name=='Dhara.blend'
me=b.data.objects['Catchment'].data
verts=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',verts)
pos=verts.reshape((501,501,3));X,Y,Z=pos.transpose(2,0,1)
assert X.min()==Y.min()==-1000 and X.max()==Y.max()==1000
A=np.arctan2(Y,X)
# Wind-cut promontories, asymmetric bay mouths and sloping outer beaches.
radius=np.minimum(984,933+45*np.sin(5*A+.42)+34*np.cos(7*A-.1)+18*np.sin(13*A)+9*np.sin(23*A+.7)+6*np.cos(41*A))
margin=radius-np.hypot(X,Y)
for x,y in [(-780,7),(-339,683),(-468,-605),(371,653),(-543,421)]:
 margin=np.maximum(margin,123-np.hypot(X-x,Y-y))
t=np.clip(margin/108,0,1)
Z[:]=np.minimum(Z,np.maximum(0,margin)*.80)*t*t*(3-2*t)+np.minimum(margin*.15,0).clip(-10,0)
# Preserve a visible band of sand above sea level.
Z[:]+=np.clip(margin/14,0,1)*np.clip((88-margin)/42,0,1)*1.65
Z[:]=np.round(Z*100)*.01
me.vertices.foreach_set('co',verts);me.update()
def cell(x,y):return (max(0,min(500,round((y+1000)/4))),max(0,min(500,round((x+1000)/4))))
for o in list(s.objects):
 if o.type!='MESH':continue
 tag=o.data.name
 if tag.startswith('Earth cut'):
  b.data.objects.remove(o,do_unlink=True);continue
 if tag.startswith(('Catchment','River and lake')):continue
 x,y,z=o.location;ij=cell(x,y)
 if margin[ij]<12:
  b.data.objects.remove(o,do_unlink=True);continue
 if margin[ij]<108:o.location.z=float(Z[ij])-.18
# Tint from the very same authored soil atlas as the review master.
im=b.data.images['Soil.png'];pixels=np.empty(2001*2001*4,'f');im.pixels.foreach_get(pixels)
rgb=np.uint8(255*np.clip(pixels.reshape(2001,2001,4)[::4,::4,:3],0,1)**(1/2.2))
rd=np.load(master.parent/'basin.npz') if (master.parent/'basin.npz').exists() else None
# Diffuse texture is encoded in vertex colours. Store road and crop masks separately.
if rd is None: raise RuntimeError('basin.npz required')
mask=np.where(rd['rd']<=4.5,1,np.where(rd['f']>0,rd['f']+1,0))
rgb[mask==1]=[192,150,101];rgb[margin<40]=[198,176,134]
base=np.zeros((501,501),dtype=[('h','<i2'),('rgb','3u1'),('kind','u1'),('coast','u1')])
base['h']=np.rint(Z*100);base['rgb']=rgb;base['kind']=mask;base['coast']=np.clip(margin+100,0,255)
proplist=[];furniture=[];geo=defaultdict(list)
objects=['wooden_crate_01','wooden_stool_02','small_wooden_table_01','brass_pot_01','wicker_basket_01','large_castle_door','barrel_03','ceramic_pot','wooden_ladder_02','rock_07']
colors={'Sal timber':(170,154,126,170),'Weathered beams':(96,78,56,170),'Mineral paint':(49,119,129,170),'Rubble':(141,131,115,85),'Ochre stone':(214,189,154,85),'Laterite':(207,140,105,89),'Dyed cloth':(189,84,38,201),'Deep recess':(34,28,23,255),'Jade current':(70,137,148,255)}
types={'Courtyard house':6,'Orchard':0,'island_tree_01':0,'rock_07':5,'Remnant':8,'Canvas market':7,'Field watch':7,'Timber causeway':10,'wild_rooibos':2,'grass_medium':3,'Millet stand':4,'Jetty':11,'Collecting tank':12}
cache={}
for o in s.objects:
 if o.type!='MESH':continue
 m=o.data;n=m.name;x,y,z=o.location;angle=o.rotation_euler.z
 if n.startswith(('Catchment','River and lake')):continue
 if n in objects and n!='rock_07':
  furniture.append((objects.index(n),x,z,y,-math.degrees(angle),o.scale.x));continue
 if n.startswith('Storage jar'):
  furniture.append((7,x,z,y,-math.degrees(angle),1.52));continue
 kind=next((v for k,v in types.items() if n.startswith(k)),None)
 if kind!=None:
  w,d,h=o.dimensions;w/=2;d/=2
  if kind==6:
   i=int(n[-2:]);w=4.8+(i%4)*.54;d=3.15+i%3*.57
  proplist.append((kind,x,y,z,w,d,angle,h))
  if kind<6:continue
 if n.startswith('Bund rail'):continue
 if m.name not in cache:
  P=np.array([v.co[:] for v in m.vertices]);T=[];C=[]
  for poly in m.polygons:
   mat=m.materials[poly.material_index];key=mat.name
   a=list(poly.vertices)
   if key.startswith('Limewash'):col=(*np.clip(np.sqrt(mat.diffuse_color[:3])*241,0,255).astype(int),115)
   elif key.startswith('Fired'):col=(*np.clip(np.sqrt(mat.diffuse_color[:3])*[182,147,120],0,255).astype(int),96)
   else:col=colors.get(key,(188,135,87,85))
   for k in range(1,len(a)-1):T.append([a[0],a[k],a[k+1]]);C.append(col)
  cache[n]=P,np.array(T),np.array(C,'B')
 P,T,C=cache[n];M=np.array(o.matrix_world)
 tri=(P@M[:3,:3].T+M[:3,3])[T]
 ids=np.floor((tri.mean(1)[:,:2]+1000)/100).astype(int)@[1,20]
 for tile in np.unique(ids):
  sub=ids==tile;geo[int(tile)].append((tri[sub],C[sub]))
def encode(data):return zlib.compress(data,9)[2:-4]
pack=bytearray(b'DHR2')
pack+=base.tobytes()
pack+=struct.pack('<I',len(proplist))
for p in proplist:pack+=struct.pack('<B7f',*p)
pack+=struct.pack('<I',len(furniture))
for p in furniture:pack+=struct.pack('<B5f',*p)
counts=[]
for i in range(400):
 data=b''
 if i in geo:
  tri=np.concatenate([a for a,c in geo[i]])
  colors=np.concatenate([c for a,c in geo[i]])
  shift=np.array([i%20*100-950,i//20*100-950,0])
  xyz=np.rint((tri-shift)*100)
  assert abs(xyz).max()<32767
  # Indexed but retain face seams for flat normals.
  out=np.zeros(len(tri),dtype=[('xyz','<i2',(3,3)),('color','4u1')])
  out['xyz']=xyz;out['color']=colors;data=out.tobytes()
 counts.append(len(data)//22)
 payload=encode(data)
 pack+=struct.pack('<II',counts[-1],len(payload))+payload
print('BEFORE',len(pack),'triangles',sum(counts),'peak district',max(counts),'objects',len(proplist),len(furniture))
out=Path('Assets/Resources/Dhara.bytes');out.write_bytes(encode(pack))
print('PACK',out.stat().st_size)
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=os.path.join(tempfile.gettempdir(),'Dhara-Coast.blend'),compress=True)
