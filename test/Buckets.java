package game.dhara;
import java.nio.file.*;
public class Buckets{
 static Match.Item reference(Match g,Match.Unit u,float range){
  Match.Item found=null;
  for(Match.Item p:g.loot){
   float d=u.dist(p.x,p.z);
   if(d<range&&g.useful(u,p)&&g.visible(u,p.x,p.z)){range=d;found=p;}
  }
  return found;
 }
 public static void main(String[] args)throws Exception{
  Basin b=new Basin(Files.readAllBytes(Paths.get("assets/basin")));
  Match g=new Match(b,71,0,79);
  int checks=0;
  for(int step=0;step<50;step++){
   for(Match.Unit u:g.units)for(float r:new float[]{.9f,2.78f,54}){
    assert g.nearest(u,r)==reference(g,u,r);checks++;
   }
   for(int i=0;i<36;i++)g.tick(1f/60);
  }
  Match.Unit h=g.hero;
  for(int j=0;j<1400;j++)g.loot.add(new Match.Item(0,0,7,0));
  g.relocate(g.loot.get(1),h.x,h.z);
  assert g.nearest(h,3)==reference(g,h,3);
  g.relocate(g.loot.get(1),900,900);
  assert g.nearest(h,3)==reference(g,h,3);
  System.out.println(checks+" exact loot queries, index growth and relocation passed");
 }
}
