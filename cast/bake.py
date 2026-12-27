import bpy,os,json
out={}
for name,src in [('Walk','Walk_forwards'),('Run','Run_jog_forwards')]:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=os.path.abspath('GLB/'+src+'.glb'))
 s=bpy.context.scene
 lo=min(a.frame_range.x for a in bpy.data.actions);hi=max(a.frame_range.y for a in bpy.data.actions)
 frames=[]
 for step in range(41):
  t=lo+(hi-lo)*step/40
  s.frame_set(int(t),subframe=t-int(t))
  def pt(n):
   x,y,z=bpy.data.objects[n].matrix_world.translation
   return [round(v,5) for v in [x,z,-y]]
  frames.append([[pt(n+'_'+side) for n in ('thigh','calf','foot','ball')] for side in 'lr'])
 print(name,lo,hi,[f[0][2] for f in frames[::5]])
 out[name]=frames
json.dump(out,open('steps.json','w'),separators=(',',':'))
