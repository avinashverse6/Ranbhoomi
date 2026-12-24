import tempfile
import bpy as b,struct,math,os
from mathutils import Vector
b.ops.wm.read_factory_settings(use_empty=True)
view=os.getenv('VALLEY_VIEW','Kesar')
source,position,target={'Hall':('valley',(-29.2,72.6,17.8),(-26,70,17.15)),'Kesar':('valley',(-62,84,25),(-42,32,22)),
 'Well':('well',(-803,-731,38),(-775,-752,12)),
 'Ford':('river',(220,-28,14),(185,-9,1))}[view]
data=list(struct.iter_unpack('<fffBBBBff',open(os.path.join(tempfile.gettempdir(),source+"-mesh.bin"),'rb').read()))
verts=[(x,-z,y) for x,y,z,*_ in data]
faces=[(i,i+1,i+2) for i in range(0,len(data),3)]
me=b.data.meshes.new('Fort');me.from_pydata(verts,[],faces);me.update()
col=me.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='POINT')
for i,c in enumerate(data):col.data[i].color=[(j/255)**2.2 for j in c[3:6]]+[1]
uv=me.uv_layers.new()
for i,p in enumerate(me.polygons):
 tag=data[i*3][6];p.material_index={30:4,55:5,140:6,115:7,201:8,16:9,28:10,44:11,244:12}.get(tag,tag//85)
 if tag==0 and data[i*3][3]>248:p.material_index=14
 if tag==0 and abs(sum(data[j][0] for j in range(3*i,3*i+3))/3-200)<20:p.material_index=13
 for j in range(i*3,i*3+3):
  if tag in (16,28,44,30,55,140):uv.data[j].uv=data[j][-2:];continue
  x,y,z=verts[j]
  scale=[.124,.23,.36,1.67][data[j][6]//85]
  uv.data[j].uv=(x*scale,-y*scale) if abs(p.normal.z)>.58 else ((-y if abs(p.normal.x)>.7 else x)*scale,z*scale)
for name in ['grass_ground','sandstone_blocks_05','wood_table_001','brown_mud_leaves_01','island_tree_01_leaves_diff','fern_02_Diffuse','namaqualand_boulder_03_Diffuse','plastered_wall_03_Diffuse','fabric_pattern_07_col_1','Canopy','Thicket','Tuft','Water','ganges_river_pebbles','brown_mud_03']:
 mat=b.data.materials.new(name);mat.use_nodes=True
 ns=mat.node_tree.nodes;v=ns.new('ShaderNodeVertexColor');v.layer_name='Tint'
 bs=ns.get('Principled BSDF');link=mat.node_tree.links.new
 bs.inputs["Roughness"].default_value=.91
 if name=='Water':
  bs.inputs[0].default_value=(.014,.108,.12,1);bs.inputs['Roughness'].default_value=.17
  bump=ns.new('ShaderNodeBump');noise=ns.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=3
  link(ns.new('ShaderNodeNewGeometry').outputs['Position'],noise.inputs[0]);link(noise.outputs[0],bump.inputs['Height']);bump.inputs['Strength'].default_value=.16;link(bump.outputs[0],bs.inputs['Normal']);me.materials.append(mat);continue
 if name in ('Canopy','Thicket','Tuft'):
  tex=ns.new('ShaderNodeTexImage');tex.image=b.data.images.load(os.path.abspath('Assets/Resources/'+name+'.png'))
  link(tex.outputs[0],bs.inputs[0]);link(tex.outputs[1],bs.inputs['Alpha']);me.materials.append(mat);continue
 img=ns.new('ShaderNodeTexImage');img.image=b.data.images.load(os.path.abspath('Assets/Resources/'+name+'.jpg'))
 mix=ns.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.98 if name in ('grass_ground','brown_mud_03') else .81
 link=mat.node_tree.links.new;link(v.outputs[0],mix.inputs[1]);link(img.outputs[0],mix.inputs[2]);link(mix.outputs[0],ns.get('Principled BSDF').inputs[0]);me.materials.append(mat)
 if name in ['island_tree_01_leaves_diff','fern_02_Diffuse']:
  mask=ns.new('ShaderNodeTexImage');key='fern_02_Alpha' if name=='fern_02_Diffuse' else 'island_tree_01_leaves_alpha'
  mask.image=b.data.images.load(os.path.abspath('Assets/Resources/'+key+'.jpg'));link(mask.outputs[0],ns.get('Principled BSDF').inputs['Alpha'])
o=b.data.objects.new('Fort',me);b.context.collection.objects.link(o)
with open('Assets/Resources/Market.bytes','rb') as stream:
 poses=list(struct.iter_unpack('<i5f',open(os.path.join(tempfile.gettempdir(),'market-poses.bin'),'rb').read()))
 for k,name in enumerate(['wooden_crate_01','wooden_stool_02','small_wooden_table_01','brass_pot_01','wicker_basket_01','large_castle_door','barrel_03','ceramic_pot','wooden_ladder_02','rock_07']):
  n=struct.unpack('<i',stream.read(4))[0];points=list(struct.iter_unpack('<5f',stream.read(n*20)))
  mesh=b.data.meshes.new(name);mesh.from_pydata([(x,-z,y) for x,y,z,u,v in points],[],[(i,i+1,i+2) for i in range(0,n,3)])
  layer=mesh.uv_layers.new()
  for j,entry in enumerate(points):layer.data[j].uv=entry[-2:]
  mat=b.data.materials.new(name);mat.use_nodes=True;ns=mat.node_tree.nodes
  tex=ns.new('ShaderNodeTexImage');tex.image=b.data.images.load(os.path.abspath('Assets/Resources/'+name+'.jpg'))
  mat.node_tree.links.new(tex.outputs[0],ns.get('Principled BSDF').inputs[0]);mesh.materials.append(mat)
  for i,x,y,z,a,size in poses:
   if i!=k or abs(x-target[0])>62 or abs(-z-target[1])>62:continue
   obj=b.data.objects.new(name,mesh);b.context.collection.objects.link(obj);obj.location=(x,-z,y);obj.rotation_euler.z=math.radians(a);obj.scale=(size,)*3
s=b.context.scene;s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=False;s.cycles.max_bounces=1
s.world=b.data.worlds.new('sky');s.world.color=(.6,.76,.9)
s.cycles.transparent_max_bounces=12
s.world.use_nodes=True
nodes=s.world.node_tree.nodes;sky=nodes.new('ShaderNodeTexEnvironment')
sky.image=b.data.images.load(os.path.abspath('Assets/Resources/kloofendal_48d_partly_cloudy_puresky.hdr'))
mix=nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.65,.74,.88,1)
link=s.world.node_tree.links.new
link(nodes.new('ShaderNodeLightPath').outputs['Is Camera Ray'],mix.inputs[0])
link(sky.outputs[0],mix.inputs[2]);link(mix.outputs[0],nodes['Background'].inputs[0])
nodes['Background'].inputs[1].default_value=.72
s.cycles.sample_clamp_direct=4
b.ops.object.light_add(type='SUN',rotation=(.45,.65,-.56));l=b.context.object;l.data.energy=2.2;l.data.angle=.2
if view=="Hall":
 b.ops.object.light_add(type="AREA",location=(-28,71.3,18.95));lamp=b.context.object;lamp.data.energy=155;lamp.data.size=2.7;lamp.data.color=(1,.84,.65)
b.ops.object.camera_add(location=position);s.camera=b.context.object;s.camera.rotation_euler=(Vector(target)-s.camera.location).to_track_quat('-Z','Y').to_euler();s.camera.data.lens=27
s.render.resolution_x=1152;s.render.resolution_y=648;s.render.image_settings.file_format="JPEG";s.render.image_settings.quality=92
s.render.filepath=os.path.abspath("Docs/"+view+"-Blender.jpg")
b.ops.render.render(write_still=True)
