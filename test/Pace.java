package game.dhara;
import java.nio.file.*;
public class Pace {
 public static void main(String[] args)throws Exception{
  Basin b=new Basin(Files.readAllBytes(Paths.get("assets/basin")));
  int first=0,stalled=0,total=0,interrupted=0,alive90=0,alive180=0;
  for(int seed=0;seed<9;seed++){
   Match g=new Match(b,71+seed,seed,79);
   float[] xs=new float[80],zs=new float[80];boolean seen=false;
   for(int tick=0;tick<=60*200;tick++){
    g.hero.hp=100;g.tick(1f/60);
    if(tick==5400)alive90+=g.alive;
    if(tick==10800)alive180+=g.alive;
    if(tick%60!=0)continue;
    for(int i=1;i<80;i++){
     Match.Unit u=g.units[i];if(u.hp<=0)continue;
     if(!seen&&u.dist(g.hero.x,g.hero.z)<25&&g.visible(g.hero,u.x,u.z)){seen=true;first+=tick/60;}
     if(tick%600==0){
      if(tick>0&&u.dist(u.tx,u.tz)>4){total++;if(u.dist(xs[i],zs[i])<1)stalled++;}
      xs[i]=u.x;zs[i]=u.z;
     }
    }
   }
   if(!seen)interrupted++;
  }
  assert interrupted==0&&first<210&&stalled*20<total&&alive90>alive180&&alive180>9;
  System.out.println("Pace seen="+(9-interrupted)+" first sum="+first+" stationary windows="+stalled+"/"+total+" survivors sums 90/180="+alive90+"/"+alive180);
 }
}
