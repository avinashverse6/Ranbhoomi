# Render original geometry to a pair of masked impostor planes for mobile.
import bpy as b,os,math,sys
from mathutils import Vector
root=sys.argv[-1]
name=os.environ.get('PLANT','island_tree_01')
target={'island_tree_01':'Canopy','wild_rooibos_bush':'Thicket','grass_medium_01':'Tuft'}[name]
b.ops.wm.read_factory_settings(use_empty=True)
b.ops.import_scene.gltf(filepath=os.path.join(root,name+'.gltf'))
o=next(o for o in b.context.scene.objects if o.type=='MESH')
for mat in list(b.data.materials):
 if not mat.use_nodes:continue
 mat.use_nodes=True;mat.node_tree.nodes.clear()
 nodes=mat.node_tree.nodes;links=mat.node_tree.links
 out=nodes.new('ShaderNodeOutputMaterial');diff=nodes.new('ShaderNodeBsdfDiffuse')
 leaves=name!='island_tree_01' or 'leaves' in mat.name
 if leaves:
  for src,channel in [('diff','color'),('alpha','alpha')]:
   tex=nodes.new('ShaderNodeTexImage')
   if name=='island_tree_01':srcfile=os.path.abspath('Assets/Resources/island_tree_01_leaves_'+src+'.jpg')
   else:srcfile=os.path.join(root,name+'-'+(name+'_diff_1k.jpg' if src=='diff' else 'alpha.jpg'))
   tex.image=b.data.images.load(srcfile)
   if channel=='color':links.new(tex.outputs[0],diff.inputs[0])
   else:
    mix=nodes.new('ShaderNodeMixShader');trans=nodes.new('ShaderNodeBsdfTransparent')
    links.new(tex.outputs[0],mix.inputs[0]);links.new(trans.outputs[0],mix.inputs[1]);links.new(diff.outputs[0],mix.inputs[2]);links.new(mix.outputs[0],out.inputs[0])
 else:
  diff.inputs[0].default_value=(.135,.074,.033,1);links.new(diff.outputs[0],out.inputs[0])
s=b.context.scene;s.render.engine='CYCLES';s.cycles.samples=6;s.cycles.use_denoising=False;s.cycles.max_bounces=1;s.cycles.transparent_max_bounces=8
s.world=b.data.worlds.new('Cloud');s.world.color=(.72,.8,.9)
b.ops.object.light_add(type='SUN',rotation=(.5,-.4,-.3))
b.context.object.data.energy=3
b.ops.object.camera_add(location=(0,-12,2.45),rotation=(math.pi/2,0,0));s.camera=b.context.object;s.camera.data.type='ORTHO';s.camera.data.ortho_scale=5.72
if name!='island_tree_01':
 objs=[a for a in s.objects if a.type=='MESH']
 for j,obj in enumerate(objs):
  obj.location.x=(j%4-1.5)*(.14 if target=='Tuft' else .15)
  obj.location.y=(j//4)*.083
  obj.location.z=0
 b.context.view_layer.update()
 pts=[obj.matrix_world@Vector(v) for obj in objs for v in obj.bound_box]
 low=min(v.z for v in pts);hi=max(v.z for v in pts)
 x0=min(v.x for v in pts);x1=max(v.x for v in pts)
 s.camera.location.x=(x0+x1)*.5;s.camera.location.z=(low+hi)*.5
 s.camera.data.ortho_scale=max(x1-x0,hi-low)*1.03
 if target=='Tuft':s.camera.data.ortho_scale=max(x1-x0,(hi-low)*2)*1.03
s.render.resolution_x=1024;s.render.resolution_y=512 if target=='Tuft' else 1024;s.render.film_transparent=True
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA'
s.render.filepath=os.path.abspath('Assets/Resources/'+target+'.png')
b.ops.render.render(write_still=True)
