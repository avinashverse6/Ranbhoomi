"""Offline Blender 4.3 adapter. Run in project root, pass path to verified FBX after --."""
import bpy,json,struct,sys,numpy as np
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=sys.argv[-1],use_anim=False)
o=next(x for x in bpy.context.scene.objects if x.type=='MESH')
arm=next(x for x in bpy.context.scene.objects if x.type=='ARMATURE')
def axis(x):return np.array([x.x,x.z,-x.y])
source={b.name[6:]:axis(arm.matrix_world@b.head_local) for b in arm.data.bones}
b=open('assets/travel.glb','rb').read()
n=struct.unpack_from('<I',b,12)[0];g=json.loads(b[20:20+n])
a=g['accessors'][g['skins'][0]['inverseBindMatrices']]
v=g['bufferViews'][a['bufferView']]
bind=np.linalg.inv(np.frombuffer(b,'<f',a['count']*16,28+n+v.get('byteOffset',0)).reshape(-1,4,4).transpose(0,2,1))[:,:3,3]
# Fit each segment between the matching bind landmarks. Preserve UV seams.
links={}
def link(key,id,end=None,nextid=None,scale=.946):
 r=np.eye(3)
 if end:
  u=source[end]-source[key];w=bind[nextid]-bind[id]
  scale=np.linalg.norm(w)/np.linalg.norm(u)
  r=np.array(Vector(u).rotation_difference(Vector(w)).to_matrix())
 links[key]=(id,r,scale)
for k,i in [('Pelvis',1),('Spine',14),('Spine1',16),('Spine2',17),('Neck',70),('Head',73)]:link(k,i)
for s,l,u in [('L ',2,20),('R ',8,45)]:
 link(s+'Thigh',l,s+'Calf',l+2);link(s+'Calf',l+2,s+'Foot',l+4)
 link(s+'Foot',l+4,scale=.88)
 link(s+'Clavicle',u-1);link(s+'UpperArm',u,s+'Forearm',u+2);link(s+'Forearm',u+2,s+'Hand',u+4)
 link(s+'Hand',u+4,s+'Finger2',u+11)
 for f in range(5):
  base=s+'Finger'+str(f)
  for k in range(3):
   key=base+(str(k) if k else '')
   idx=u+5+f*3+k
   if k<2:link(key,idx,base+str(k+1),idx+1)
   else:links[key]=(idx,links[base+'1'][1],.94)
mesh=o.data;mesh.calc_loop_triangles()
positions=[];rotations=[];skin=[]
for vert in mesh.vertices:
 p=axis(o.matrix_world@vert.co);q=np.zeros(3);rot=np.zeros((3,3));weights={}
 for z in vert.groups:
  k=o.vertex_groups[z.group].name[6:].replace('Toe0','Foot')
  if k not in links:k='Head'
  idx,r,scale=links[k]
  if k in ['Pelvis','Spine','Spine1','Spine2','Neck','Head']:
   x=p*.94;x[1]=np.interp(p[1],[.85,1.43,1.587,1.9],[.878,1.38,1.533,1.83])
   x[2]+=.018
  else:x=bind[idx]+scale*r@(p-source[k])
  q+=x*z.weight;rot+=r*z.weight
  weights[idx]=weights.get(idx,0)+z.weight
 top=sorted(weights.items(),key=lambda a:-a[1])[:4]
 assert abs(sum(weights.values())-1)<.002
 ids=np.zeros(8)
 for i,(bone,w) in enumerate(top):ids[i]=bone;ids[i+4]=w
 ids[4:]/=ids[4:].sum()
 positions.append(q);rotations.append(rot);skin.append(ids)
out={}
for mat in o.data.materials:
 key=mat.name.split('_')[-1];rows=[];indices=[];seen={}
 for tri in mesh.loop_triangles:
  if mesh.materials[tri.material_index]!=mat:continue
  for l in tri.loops:
   i=mesh.loops[l].vertex_index;u,v=mesh.uv_layers.active.data[l].uv
   sig=(i,u,v)
   if sig not in seen:
    normal=rotations[i]@axis(o.matrix_world.to_3x3()@mesh.vertices[i].normal)
    normal/=max(.001,np.linalg.norm(normal))
    seen[sig]=len(rows);rows.append([*positions[i],u,1-v,1,1,1,1,*normal,*skin[i]])
   indices.append(seen[sig])
 out[key]=np.array(rows,'<f');out[key+'i']=np.array(indices,'<I')
 print(key,len(rows),len(indices)//3,out[key][:,:3].min(0),out[key][:,:3].max(0))
np.savez_compressed('cast/traveller.npz',**out)
