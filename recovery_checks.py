"""Host fixtures using the exact methods, flat support and a recording GL delete stub."""
from pathlib import Path
import tempfile, subprocess
src=Path("src/game/dhara")
m=(src/"Match.java").read_text()
a=(src/"Stage.java").read_text()
jump=m[m.index("float jumpPhase()"):m.index("  Basin.Feature stair;")]
clock=m[m.index("float supportPhase"):m.index(" void tick(float dt)")]
image=next(line for line in a.splitlines() if "static final class Image " in line)
policy=a[a.index(" long idleBytes;"):a.index(" boolean recoveryShown;")]
def run(name, code):
    with tempfile.TemporaryDirectory() as d:
        f=Path(d)/(name+".java")
        f.write_text(code)
        subprocess.run(["java","-ea",str(f)],check=True)

run("PhaseCheck",r'''import static java.lang.Math.*;
class PhaseCheck {
 static class Unit{
 float yaw,x,z,level,jump,vy,settle,speed;boolean riding,low;int mount;
 float dist(float prev,float z){return abs(x-prev);}
 ''' + jump + r'''
 }
 boolean aim;
 static float sinf(float a){return (float)Math.sin(a);}
 static float cosf(float a){return (float)Math.cos(a);}
 Unit hero=new Unit();PhaseCheck b=this;
 static float floor(float a){return (float)Math.floor(a);}
 float floor(float x,float z){return 0;}
 long debt;float time,rideStep,rideCycle,hoof;int stepSerial,flight;
 void tick(float dt){hero.x+=hero.speed*dt;hero.vertical(dt);}
 ''' + clock + r'''
 public static void main(String[] args){
 for(int hz:new int[]{5,10,24,30,60,90,120}){
 PhaseCheck a=new PhaseCheck();a.hero.vy=5;
 float last=0;long prev=0;
 for(int i=1;i<=hz;i++){
 long now=i*1000000000L/hz;
 a.advance(now-prev,false);prev=now;
 float phase=a.airPose(a.lag());assert Float.isFinite(phase)&&phase>=last&&phase<=1;last=phase;
 }
 assert a.hero.jump==0&&a.hero.settle==0;
 a.hero.riding=true;for(int i=0;i<60;i++)a.advance(16666667,false);
 assert abs(a.rideCycle-.45f)<.001;
 a.hero.speed=5;a.advance(16666667,false);assert abs(a.rideCycle-.45f)<.04;
 }
 System.out.println("jump and stationary to moving mount phase passed");
 }
}''')
run("RecoveryPolicy",r'''import java.util.*;
class RecoveryPolicy {
''' + image + r'''
 static class Stage{static void deleteTextures(int n,int[] ids,int i){if(!deleted.add(ids[i]))throw new AssertionError();}}
 static Set<Integer> deleted=new HashSet<>();
 Set<String> loading=new HashSet<>(),queued=new HashSet<>(),known=new HashSet<>();
 Map<String,Image> images=new HashMap<>(),meshes=new HashMap<>();
 Object pending;int boundDetail;int[] vaoScratch=new int[1];long residentTextures;boolean cacheValid=true;
 RecoveryPolicy app=this;boolean profile;static class Log{static void i(String a,String b){}}
 ''' + policy + r'''
 void put(String key,int refs,boolean dormant){Image t=new Image();t.id=images.size()+1;t.refs=refs;t.dormant=dormant;t.payload=4194304;images.put(key,t);known.add(key);residentTextures+=t.payload;if(dormant)idleBytes+=t.payload;}
 void check(){put("grass",0,false);put("fortSurface",0,false);put("relief-t",0,false);put("world",1,false);meshes.put("fortSurface",images.get("fortSurface"));
 for(int i=0;i<4;i++)put("old"+i,0,true);
 pending=this;trimTextures(true,false);pending=null;queued.add("q");trimTextures(true,false);queued.clear();loading.add("l");trimTextures(true,false);loading.clear();assert deleted.size()==0;
 trimTextures(false,true);assert deleted.size()==2;trimTextures(false,true);assert deleted.size()==2;
 trimTextures(true,true);assert deleted.size()==4&&idleBytes==0;trimTextures(true,false);
 assert deleted.size()==6&&known.equals(images.keySet())&&images.size()==2&&images.containsKey("grass")&&images.containsKey("world")&&meshes.isEmpty()&&!cacheValid&&residentTextures==8388608;
 }
 public static void main(String[] args){new RecoveryPolicy().check();System.out.println("trim policy passed");}
}''')

run("DataCheck",r'''import java.io.*;
class DataCheck {
 public static void main(String[] args)throws Exception {
  byte[] b=new byte[125771];
  new java.util.Random(7).nextBytes(b);
  for(int len:new int[]{0,1,548,65536,b.length})for(int hint:new int[]{0,1,len,len+5,Integer.MAX_VALUE}){
   byte[] result=AssetRead.read(new ByteArrayInputStream(b,0,len){
    public int available(){return hint;}
    public int read(byte[] buf,int off,int count){return super.read(buf,off,Math.min(count,499));}
   });
   assert java.util.Arrays.equals(result,java.util.Arrays.copyOf(b,len));
  }
  for(int i=0;i<=10000;i++){
   float f=i/10000f;
   float walk=(1+f+.275f)%1,run=(1+f+.10f)%1;
   assert Math.abs((1+run+.175f)%1-walk)<1e-5||Math.abs(run+.175f-walk)>.99999;
   float diff=(walk-.175f)-run;
   assert Math.abs(diff-Math.round(diff))<1e-5;
  }
  System.out.println("Stream hint and gait phase checks passed");
 }
}
''' + (src/"AssetRead.java").read_text().split("import java.io.*;")[1])
