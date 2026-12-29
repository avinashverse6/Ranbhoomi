package game.dhara;
import java.nio.file.*;
import java.util.*;
public class Survey {
 public static void main(String[] args)throws Exception{
  Basin b=new Basin(Files.readAllBytes(Paths.get("assets/basin")));
  int homes=0;
  Set<Basin.Feature> unique=new HashSet<>();
  for(ArrayList<Basin.Feature> group:b.grid)unique.addAll(group);
  for(Basin.Feature f:unique)if(f.kind==6){
   homes++;
   for(float s=-f.d-.8f;s<f.d+.8f;s+=.1f)assert !b.blocked(f.x-f.s*s,f.z+f.c*s,.38f);
   assert b.blocked(f.x+f.w*f.c,f.z+f.w*f.s,.38f);
  }
  assert homes==99;
  for(int id=0;id<2;id++){
   Match gate=new Match(b,71,0,1);Match.Unit walker=gate.units[id];
   walker.x=-353.2f;walker.z=-193;
   for(int n=0;n<90;n++)gate.walk(walker,0,-1,false,1f/60);
   assert walker.z<-198:walker.z;
   for(int side:new int[]{-1,1})assert b.blocked(-353.2f+side*2.7f,-196,.38f);
  }
  int props=0,trunks=0;
  Match m=new Match(b,71,0,5);Match.Unit hero=m.hero;
  for(Basin.Feature f:unique){
   if(f.kind==0||f.kind>=30){
    assert b.blocked(f.x,f.z,.38f);
    if(f.kind==0)trunks++;else props++;
   }
   if(f.kind!=6)continue;
   for(int side:new int[]{1,-1}){
    hero.x=f.x;hero.z=f.z;hero.riding=false;hero.vx=hero.vz=0;
    for(int i=0;i<30;i++){
     m.walk(hero,f.c*side,f.s*side,true,.05f);
     assert f.u(hero.x,hero.z)<f.w-.38f;
     assert !b.blocked(hero.x,hero.z,.38f);
    }
    assert b.blocked(f.x-f.s*f.d*side,f.z+f.c*f.d*side,1.2f);
   }
  }
  assert props>850&&trunks==4099;
  System.out.println("Blocked props "+props+" trunks "+trunks+" swept house tests "+2*homes);
  Match coast=new Match(b,71,0,5);
  coast.moveZ=1;coast.tick(1f/60);assert coast.hero.speed>0&&coast.hero.speed<2;
  for(int i=0;i<40;i++)coast.tick(1f/60);
  assert Math.abs(coast.hero.speed-3.74f)<.03f;coast.moveZ=0;coast.tick(1f/60);assert coast.hero.speed>1;
  for(int i=0;i<25;i++)coast.tick(1f/60);
  assert coast.hero.speed<.1;
  for(int[] bridge:Basin.bridges)for(int dx=-55;dx<=55;dx++){
   float x=bridge[0]+dx,z=bridge[1];assert b.floor(x,z)==2.58f&&!b.wet(x,z)&&!b.blocked(x,z,.38f);
  }
  boolean[] seen=new boolean[401*401];int[] queue=new int[seen.length];int tail=1;
  queue[0]=200*401+200;seen[queue[0]]=true;
  for(int h=0;h<tail;h++)for(int d:new int[]{1,-1,401,-401}){
   int id=queue[h]+d;if(seen[id])continue;
   float x=queue[h]%401*5-1000,z=queue[h]/401*5-1000;boolean ok=true;
   for(int k=1;k<=5;k++)if(b.blocked(x+k*(d%401),z+k*(d/401),.38f))ok=false;
   if(ok){queue[tail++]=id;seen[id]=true;}
  }
  for(float[] p:Basin.sites){
   boolean reached=false;
   for(int i=0;i<tail;i++)if(Math.hypot(queue[i]%401*5-1000-p[0],queue[i]/401*5-1000-p[1])<15)reached=true;
   assert reached;
  }
  System.out.println(homes+" houses, 3 bridges, 9 regions, "+tail+" connected samples");assert tail>95000;
 }
}
