"""Blender headless importer for local CC0 glTF files and mobile detail meshes."""
import bpy as b,os,sys,struct
from mathutils import Vector
folder=sys.argv[-1]
names='wooden_crate_01 wooden_stool_02 small_wooden_table_01 brass_pot_01 wicker_basket_01 large_castle_door barrel_03 ceramic_pot wooden_ladder_02 rock_07'.split()
with open('Assets/Resources/Market.bytes','wb') as f:
 for name in names:
  b.ops.wm.read_factory_settings(use_empty=True)
  b.ops.import_scene.gltf(filepath=os.path.join(folder,name+'.gltf'))
  objs=[o for o in b.context.scene.objects if o.type=='MESH']
  b.ops.object.select_all(action='DESELECT')
  for o in objs:o.select_set(True)
  b.context.view_layer.objects.active=objs[0]
  if len(objs)>1:b.ops.object.join()
  o=b.context.object
  mod=o.modifiers.new('Mobile','DECIMATE');mod.ratio=min(1,1350/sum(len(face.vertices)-2 for face in o.data.polygons));mod.use_collapse_triangulate=True
  b.ops.object.modifier_apply(modifier=mod.name)
  me=o.data;me.calc_loop_triangles()
  world=[o.matrix_world@v.co for v in me.vertices]
  lo=Vector([min(p[i] for p in world) for i in range(3)])
  hi=Vector([max(p[i] for p in world) for i in range(3)])
  mid=(lo+hi)*.5;mid.z=lo.z
  print('Detail',name,len(me.loop_triangles),hi-lo,flush=True)
  f.write(struct.pack('<I',len(me.loop_triangles)*3))
  for tri in me.loop_triangles:
   for k in tri.loops:
    v=world[me.loops[k].vertex_index]-mid
    u=me.uv_layers.active.data[k].uv
    f.write(struct.pack('<5f',v.x,v.z,-v.y,u.x,u.y))
