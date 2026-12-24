"""Render cropped closed hand geometry exported by Tests/Host. Local socket space."""
import bpy as b,math,struct,tempfile,os
from mathutils import Vector,Matrix
b.ops.wm.read_factory_settings(use_empty=True)
f=open(os.path.join(tempfile.gettempdir(),'hand.bin'),'rb')
def read():
 n,t=struct.unpack('<ii',f.read(8))
 return list(struct.iter_unpack('<fffBBB',f.read(n*15))),list(struct.iter_unpack('<iii',f.read(t*4)))
sword=read()
M=Matrix.Rotation(math.radians(-31.8),3,'Y')@Matrix.Rotation(math.radians(71.8),3,'X')
def model(raw,pos,rot,offset,i):
 coords,faces=raw
 pts=[rot@(Vector(c[:3])-pos) for c in coords]
 # retain just the hand, cuff, grip and start of blade
 ids={k for k,p in enumerate(pts) if abs(p[0])<.113 and abs(p[2])<.132 and -.134<p[1]<.18}
 mesh=b.data.meshes.new('Socket')
 mat=b.data.materials.new('Colour');mat.use_nodes=True
 vc=mat.node_tree.nodes.new('ShaderNodeVertexColor');vc.layer_name='Colour'
 mat.node_tree.links.new(vc.outputs[0],mat.node_tree.nodes.get('Principled BSDF').inputs[0])
 mesh.from_pydata([(p.x,-p.z,p.y) for p in pts],[],[trip for trip in faces if all(j in ids for j in trip)])
 col=mesh.color_attributes.new(name='Colour',type='FLOAT_COLOR',domain='POINT')
 for k in ids:col.data[k].color=[(j/255)**2.2 for j in coords[k][3:]]+[1]
 if raw is not sword:
  for poly in mesh.polygons:poly.use_smooth=True
 mesh.materials.append(mat);o=b.data.objects.new('Detail',mesh);b.context.collection.objects.link(o)
 o.location.x=offset;o.rotation_euler.z=[.65,-.34,1.67][i]
for i in range(3):
 pos=Vector(struct.unpack('<fff',f.read(12)))
 model(read(),pos,M.transposed(),(i-1)*.268,i)
 model(sword,Vector((0,0,0)),Matrix.Identity(3),(i-1)*.268,i)
s=b.context.scene;s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=False
s.world=b.data.worlds.new('Fill');s.world.color=(.35,.4,.47)
b.ops.object.light_add(type='AREA',location=(.28,-.6,.58));l=b.context.object;l.data.energy=19;l.data.size=.52;l.rotation_euler=(-l.location).to_track_quat('-Z','Y').to_euler()
b.ops.object.camera_add(location=(0,-1,.04),rotation=(math.pi/2,0,0));s.camera=b.context.object;s.camera.data.type='ORTHO';s.camera.data.ortho_scale=.81
s.render.resolution_x=1224;s.render.resolution_y=441;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=94
s.render.filepath=os.path.abspath('Docs/Grip-Blender.jpg')
b.ops.render.render(write_still=True)
