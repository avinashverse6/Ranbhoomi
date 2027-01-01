package game.dhara;
import java.nio.file.*;
public class Motion{
 public static void main(String[] args)throws Exception{
  Basin b=new Basin(Files.readAllBytes(Paths.get("assets/basin")));
  for(int site=0;site<9;site++){
   Match ref=null;
   for(int rate:new int[]{60,5,10,15,30,120}){
    Match m=new Match(b,71,site,79);long old=0;int steps=0;
    for(int i=1;i<=rate*4;i++){
     if(i==rate+1)m.hero.leap();
     m.moveX=i<=rate*2?.56f:0;m.moveZ=i<=rate*3?.8f:0;
     long now=i*1000000000L/rate;steps+=m.advance(now-old,false);old=now;
     assert !b.blocked(m.hero.x,m.hero.z,.38f)&&m.lag()>=0&&m.lag()<=1;
     assert m.hero.jump>=0;
    }
    assert steps==240&&m.hero.jump==0&&m.hero.speed<.02f;
    if(ref==null)ref=m;
    assert Math.abs(ref.gaitPhase()-m.gaitPhase())<.0001f;
    assert m.gaitPhase()>=0&&m.gaitPhase()<1;
    assert m.hero.dist(ref.hero.x,ref.hero.z)<.001f&&Math.abs(m.travel-ref.travel)<.001f;
    assert m.advance(2000000000L,false)==15;
   }
  }
  for(int rate:new int[]{5,15,30,60,120}){
   Match m=new Match(b,71,0,79);m.aim=true;m.moveZ=-.37f;
   long old=0;int reverse=0;
   for(int i=1;i<=rate*2;i++){
    long now=i*1000000000L/rate;m.advance(now-old,false);old=now;
    assert m.gaitPhase()>=0&&m.gaitPhase()<1;
    if(m.phaseStep<0)reverse++;
   }
   assert reverse>0&&m.stepSerial>0;
   m.aim=false;m.advance(34000000L,false);assert m.phaseStep>=0;
  }
  for(int dir:new int[]{-1,1})for(int rate:new int[]{5,30,120}){
   Match m=new Match(b,71,0,79);m.aim=true;m.moveX=.37f*dir;
   long old=0;int side=0;
   for(int i=1;i<=rate;i++){
    long now=i*1000000000L/rate;m.advance(now-old,false);old=now;
    assert m.gaitPhase()>=0&&m.gaitPhase()<1;
    if(m.lateral){assert m.phaseStep*dir>0;side++;}
   }
   assert side>0;m.aim=false;m.advance(34000000L,false);assert !m.lateral;
  }
  for(int dir:new int[]{-1,1})for(int rate:new int[]{5,30,120}){
   Match m=new Match(b,71,0,79);m.aim=true;long old=0;boolean walked=false,ran=false;
   for(int i=1;i<=rate*2;i++){
    m.sprint=i>rate;m.moveZ=m.sprint?.68f:.26f;m.moveX=dir*m.moveZ;
    long now=i*1000000000L/rate;m.advance(now-old,false);old=now;
    if(m.diagonal==dir){if(m.runningPose)ran=true;else walked=true;}
    assert m.gaitPhase()>=0&&m.gaitPhase()<1;
   }
   assert walked&&ran;m.aim=false;m.advance(34000000L,false);assert m.diagonal==0;
  }
  Match.Unit airborne=new Match.Unit(0,0,0);airborne.leap();
  float phase=0;int recovery=0;
  for(int i=0;i<60;i++){
   airborne.vertical(1f/60);
   float next=airborne.jumpPhase();
   assert next>=phase&&next-phase<.04f;
   if(airborne.settle>0){assert airborne.jump==0&&next>=.799f;recovery++;}
   phase=next;
  }
  assert recovery>=8&&recovery<=10&&airborne.settle==0;
  Match g=new Match(b,71,0,2);Match.Unit a=g.units[1];g.hurt(a,2,g.hero);
  assert g.ping>1&&g.pingX==a.x&&g.pingZ==a.z;
  for(int k=0;k<90;k++)g.tick(1f/60);
  assert g.ping==0;
  System.out.println("54 cadence runs, stop, jump, bounded debt and minimap expiry passed");
 }
}
