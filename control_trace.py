"""Apply the matching diagnostic only to the pinned control in disposable CI."""
from pathlib import Path
d=Path("src/game/dhara")
trial=(Path(__file__).parent/d/'Trial.java').read_text()
(d/'Trial.java').write_text(trial.replace('app.game.comparison=true;',''))
p=d/'Main.java';s=p.read_text().replace('game.time>=19','game.time>=36');s=s.replace('class Transfer {ByteBuffer bytes;','class Transfer {int payload;ByteBuffer bytes;').replace('b.recycle();','b.recycle();t.payload=t.bytes.capacity();').replace('t.bytes.flip();return t;', 't.bytes.flip();t.payload=t.bytes.capacity();return t;')
p.write_text(s)
p=d/'Rig.java';s=p.read_text().replace('run.phase>=2','run.phase==6');s=s.replace('class Transfer {ByteBuffer bytes;','class Transfer {int payload;ByteBuffer bytes;').replace('b.recycle();','b.recycle();t.payload=t.bytes.capacity();').replace('t.bytes.flip();return t;', 't.bytes.flip();t.payload=t.bytes.capacity();return t;')
p.write_text(s)
p=d/'Stage.java';s=p.read_text().replace('class Image {int id,refs;', 'class Image {int id,refs;long payload;').replace('long fence,waitingSince;', 'long requested,payload,fence,waitingSince;').replace('int token=generation;', 'int token=generation;long requested=System.nanoTime();').replace('value.token=token;', 'value.token=token;value.requested=requested;')
s=s.replace('   if(cell){\n    if(m.bones','   m.payload+=(long)size*(cell?32:m.bones>0?80:48)+(long)p.count*(cell?2:4);\n   if(cell){\n    if(m.bones')
s=s.replace('Image image=new Image();image.id=t.id;', '''Image image=new Image();image.id=t.id;
   image.payload=t.payload;
   residentTextures+=image.payload;''')
s=s.replace('  meshes.put(m.name,m);', '''  if(m.compact)maxChunk=Math.max(maxChunk,System.nanoTime()-m.requested);
  residentGeometry+=m.payload;
  meshes.put(m.name,m);''').replace(' void drop(Mesh m){',' void drop(Mesh m){\n  residentGeometry-=m.payload;').replace('images.remove(p.texture);','residentTextures-=t.payload;images.remove(p.texture);').replace('  backdrop=0;copyProgram=0;', '  residentTextures=residentGeometry=0;backdrop=0;copyProgram=0;')
s=s.replace(' long stamp,prev,peak;', ' long residentTextures,residentGeometry,maxChunk;\n long stamp,prev,peak;').replace('long cpu=app.profile?', 'maxChunk=0;int shown=0,rejected=0;\n  long cpu=app.profile||run!=null?').replace('if(groupedAt[i]||hidden(d))continue;', 'if(groupedAt[i])continue;if(hidden(d)){rejected++;continue;}').replace('if(m!=null)draw(m,d,false);','if(m!=null){shown+=copies;draw(m,d,false);}')
s=s.replace('  submitNs+=System.nanoTime()-start;', '''  if(run!=null)run.record(android.os.Debug.threadCpuTimeNanos()-cpu,System.nanoTime()-start,afterUpload-start,draws,triangles,shown,rejected,residentTextures,residentGeometry,maxChunk);
  submitNs+=System.nanoTime()-start;''')
s=s.replace('class Transfer {ByteBuffer bytes;','class Transfer {int payload;ByteBuffer bytes;').replace('b.recycle();','b.recycle();t.payload=t.bytes.capacity();').replace('t.bytes.flip();return t;', 't.bytes.flip();t.payload=t.bytes.capacity();return t;')
p.write_text(s)
