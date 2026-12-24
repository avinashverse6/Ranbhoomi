import os
import bpy as b,struct,math
from mathutils import Vector,Matrix
b.ops.wm.read_factory_settings(use_empty=True)
for nlook,name in enumerate(['Guard','Ranger','Court']):
 f=open('Assets/Resources/'+name+'.bytes','rb')
 n,m=struct.unpack('<ii',f.read(8))
 bones=[(0,0,0),(-.118,.932,-.014),(.118,.932,-.014),(-.18,1.44,-.011),(.18,1.44,-.011)]
 bones+=[(-.169,.485,.007),(.169,.485,.007),(-.335,1.25,-.013),(.335,1.25,-.013)]
 def pose(v,k):
  if k>=9:return v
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
 mat=b.data.materials.new('cloth');mat.use_nodes=True;mat.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value=.82
 ns=mat.node_tree.nodes;v=ns.new('ShaderNodeVertexColor');v.layer_name='Tint';link=mat.node_tree.links.new
 layer=me.uv_layers.new()
 for loop in me.loops:
  x,y,z=verts[loop.vertex_index];layer.data[loop.index].uv=((3*x-.72*y)*.86,z*2.58)
 tex=ns.new('ShaderNodeTexImage');tex.image=b.data.images.load(os.path.abspath('Assets/Resources/fabric_pattern_07_col_1.jpg'))
 mix=ns.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.38
 link(v.outputs[0],mix.inputs[1]);link(tex.outputs[0],mix.inputs[2]);link(mix.outputs[0],ns.get('Principled BSDF').inputs[0]);me.materials.append(mat)
 skin=mat.copy();nodes=skin.node_tree.nodes;skin.node_tree.links.new(nodes.get('Color Attribute').outputs[0] if nodes.get('Color Attribute') else next(n for n in nodes if n.type=='VERTEX_COLOR').outputs[0],nodes.get('Principled BSDF').inputs[0]);me.materials.append(skin)
 for p in me.polygons:
  if p.center.z>1.48 or p.center.z<.31:p.material_index=1
 o=b.data.objects.new(name,me);b.context.collection.objects.link(o);o.location.x=(nlook-1)*1.05;o.rotation_euler.z=[.28,-.39,.31][nlook]
s=b.context.scene;s.render.engine='CYCLES';s.cycles.samples=20;s.cycles.use_denoising=False
s.world=b.data.worlds.new('sky');s.world.color=(.44,.5,.52)
b.ops.object.light_add(type='AREA',location=(2,-3,4));l=b.context.object;l.data.energy=480;l.data.shape='DISK';l.data.size=3;l.rotation_euler=(Vector((0,0,1))-l.location).to_track_quat('-Z','Y').to_euler()
b.ops.object.camera_add(location=(0,-5,.95),rotation=(math.pi/2,0,0));s.camera=b.context.object;s.camera.data.type='ORTHO';s.camera.data.ortho_scale=3.24
s.render.resolution_x=1450;s.render.resolution_y=985;view='Wardrobe';s.render.image_settings.file_format="JPEG";s.render.image_settings.quality=92
s.render.filepath=os.path.abspath("Docs/"+view+"-Blender.jpg")
b.ops.render.render(write_still=True)
# Second plate uses the same cast and mesh colours. No camera retouching.
for i,name in enumerate(['Guard','Ranger','Court']):
 o=b.data.objects[name];o.location.x=(i-1)*.401
 o.location.z=[0,.076,-.044][i]
 o.rotation_euler.z=[.26,-.38,.14][i]
s.camera.data.ortho_scale=1.22;s.camera.location.z=1.635
s.render.resolution_x=1512;s.render.resolution_y=542
s.render.filepath=os.path.abspath("Docs/Portraits-Blender.jpg");b.ops.render.render(write_still=True)
