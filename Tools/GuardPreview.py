import os
import bpy as b,struct,math
from mathutils import Vector,Matrix
b.ops.wm.read_factory_settings(use_empty=True)
f=open('Assets/Resources/Guard.bytes','rb')
n,m=struct.unpack('<ii',f.read(8))
bones=[(0,0,0),(-.118,.932,-.014),(.118,.932,-.014),(-.18,1.44,-.011),(.18,1.44,-.011)]
bones+=[(-.169,.485,.007),(.169,.485,.007),(-.335,1.25,-.013),(.335,1.25,-.013)]
def pose(v,k):
 if k>4:return pose(v,k-4)
 a=[0,6,-6,28,-28][k]
 p=Vector(bones[k])
 return p+Matrix.Rotation(math.radians(a),3,'Z')@(v-p)
verts=[];colors=[]
for i in range(n):
 x,y,z,c,k,l,w=struct.unpack('<fffIBBf',f.read(22));v=Vector((x,y,z));p=pose(v,k)*w+pose(v,l)*(1-w)
 verts.append((p.x,-p.z,p.y))
 colors.append([((c>>s&255)/255)**2.2 for s in [16,8,0]]+[1])
faces=[struct.unpack('<HHH',f.read(6)) for i in range(m)]
me=b.data.meshes.new('Guard');me.from_pydata(verts,[],faces);me.update()
col=me.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='POINT')
for i,c in enumerate(colors):col.data[i].color=c
for p in me.polygons:p.use_smooth=True
mat=b.data.materials.new('cloth');mat.use_nodes=True
ns=mat.node_tree.nodes;v=ns.new('ShaderNodeVertexColor');v.layer_name='Tint';mat.node_tree.links.new(v.outputs[0],ns.get('Principled BSDF').inputs[0]);me.materials.append(mat)
for i in range(2):
 o=b.data.objects.new('Guard',me);b.context.collection.objects.link(o);o.location.x=i*.86-.43;o.rotation_euler.z=.43 if not i else 2.63
s=b.context.scene;s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=False
s.world=b.data.worlds.new('sky');s.world.color=(.44,.5,.52)
b.ops.object.light_add(type='AREA',location=(2,-3,4));l=b.context.object;l.data.energy=480;l.data.shape='DISK';l.data.size=3;l.rotation_euler=(Vector((0,0,1))-l.location).to_track_quat('-Z','Y').to_euler()
b.ops.object.camera_add(location=(0,-5,.95),rotation=(math.pi/2,0,0));s.camera=b.context.object;s.camera.data.type='ORTHO';s.camera.data.ortho_scale=2.06
s.render.resolution_x=850;s.render.resolution_y=850;s.render.filepath=os.path.abspath("Builds/Valley-guard.png");b.ops.render.render(write_still=True)
