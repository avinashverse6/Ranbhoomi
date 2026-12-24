import tempfile
import bpy as b,struct,math,os
from mathutils import Vector
b.ops.wm.read_factory_settings(use_empty=True)
data=list(struct.iter_unpack('<fffBBBB',open(os.path.join(tempfile.gettempdir(),"valley-mesh.bin"),'rb').read()))
verts=[(x,-z,y) for x,y,z,*_ in data]
faces=[(i,i+1,i+2) for i in range(0,len(data),3)]
me=b.data.meshes.new('Fort');me.from_pydata(verts,[],faces);me.update()
col=me.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='POINT')
for i,c in enumerate(data):col.data[i].color=[(j/255)**2.2 for j in c[3:6]]+[1]
uv=me.uv_layers.new()
for i,p in enumerate(me.polygons):
 p.material_index=data[i*3][6]//85
 for j in range(i*3,i*3+3):
  x,y,z=verts[j]
  scale=[.124,.23,.36,1.67][data[j][6]//85]
  uv.data[j].uv=(x*scale,-y*scale) if abs(p.normal.z)>.58 else ((-y if abs(p.normal.x)>.7 else x)*scale,z*scale)
for name in ['grass_path_2','sandstone_blocks_05','wood_table_001','brown_mud_leaves_01']:
 mat=b.data.materials.new(name);mat.use_nodes=True
 ns=mat.node_tree.nodes;v=ns.new('ShaderNodeVertexColor');v.layer_name='Tint'
 img=ns.new('ShaderNodeTexImage');img.image=b.data.images.load(os.path.abspath('Assets/Resources/'+name+'.jpg'))
 mix=ns.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.25 if name=='brown_mud_leaves_01' else .81
 link=mat.node_tree.links.new;link(v.outputs[0],mix.inputs[1]);link(img.outputs[0],mix.inputs[2]);link(mix.outputs[0],ns.get('Principled BSDF').inputs[0]);me.materials.append(mat)
o=b.data.objects.new('Fort',me);b.context.collection.objects.link(o)
s=b.context.scene;s.render.engine='CYCLES';s.cycles.samples=5;s.cycles.use_denoising=False;s.cycles.max_bounces=1
s.world=b.data.worlds.new('sky');s.world.color=(.6,.76,.9)
b.ops.object.light_add(type='SUN',rotation=(.45,.65,-.56));l=b.context.object;l.data.energy=4;l.data.angle=.2
b.ops.object.camera_add(location=(-87,124,61));s.camera=b.context.object;s.camera.rotation_euler=(Vector((-48,51,31))-s.camera.location).to_track_quat('-Z','Y').to_euler();s.camera.data.lens=27
s.render.resolution_x=1152;s.render.resolution_y=648;s.render.filepath=os.path.abspath("Builds/Kesar.png");b.ops.render.render(write_still=True)
