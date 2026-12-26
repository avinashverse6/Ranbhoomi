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
