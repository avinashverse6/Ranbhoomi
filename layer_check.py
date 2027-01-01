"""Host replay of the runtime pose mixer before slope correction and GPU upload."""
import pathlib,subprocess,sys,tempfile
stage=pathlib.Path('src/game/dhara/Stage.java').read_text()
mixer=stage[stage.index(' final FloatBuffer pose='):stage.index('  // Move each ankle')]
source="""import java.nio.*;
import java.nio.file.*;
import java.util.*;
class LayerCheck {
 static class Rig {static class Draw{int index;String clip="ArcHold";float turnCycle,turnWeight,phase,legs=-1;int diagonal;boolean walkLegs,sideLegs;}}
 static class Clip{int frames;float[] keys;}
 static class Mesh{
  String name;int bones;Map<String,Clip> clips=new HashMap<>();
  Mesh(String n)throws Exception{
   name=n;
   ByteBuffer b=ByteBuffer.wrap(Files.readAllBytes(Paths.get("out/mobile/"+n+".mesh"))).order(ByteOrder.LITTLE_ENDIAN);
   bones=b.getInt();int count=b.getInt();b.getInt();
   assert bones==80;
   for(int i=0;i<count;i++){
    byte[] label=new byte[b.getInt()];b.get(label);
    Clip c=new Clip();c.frames=b.getInt();c.keys=new float[c.frames*bones*12];
    for(int j=0;j<c.keys.length;j++)c.keys[j]=b.getFloat();
    clips.put(new String(label).replace(n+"_",""),c);
   }
  }
 }
"""+mixer+"""
 }
 void run(Mesh mesh,int rate){
  dt=1f/rate;
  Rig.Draw d=new Rig.Draw();
  animate(mesh,d);
  float[] base=previous[0].clone();
  double worst=0;
  for(int i=1;i<=3;i++){
   float[] start=previous[0].clone();
   d.legs=i==3?-1:i==1?.275f:.10f;d.walkLegs=i==1;
   animate(mesh,d);
   float[] first=previous[0].clone();
   for(int k=0;k<rate;k++)animate(mesh,d);
   double delta=0,full=0;
   for(int k=0;k<960;k++){
    if(k<12||k>=156)assert first[k]==base[k]&&previous[0][k]==base[k];
    delta+=Math.pow(first[k]-start[k],2);
    full+=Math.pow(previous[0][k]-start[k],2);
   }
   assert full>0;
   worst=Math.max(worst,Math.sqrt(delta/full));
  }
  assert Arrays.equals(previous[0],base);
  System.out.printf("%s %d Hz largest first-frame fraction %.3f%n",mesh.name,rate,worst);
  assert worst<.81;
 }
 public static void main(String[] args)throws Exception{
  for(String name:new String[]{"travel","courier"}){
   Mesh m=new Mesh(name);
   for(int hz:new int[]{10,15,30,60})new LayerCheck().run(m,hz);
  }
 }
}
"""
with tempfile.TemporaryDirectory() as d:
    p=pathlib.Path(d)/'LayerCheck.java'
    p.write_text(source+pathlib.Path("src/game/dhara/Pivot.java").read_text().replace("package game.dhara;",""))
    subprocess.run([*(sys.argv[1:] or ['javac']),'-d',d,str(p)],check=True)
    subprocess.run(['java','-ea','-cp',d,'LayerCheck'],check=True)
