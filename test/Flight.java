package game.dhara;
import java.nio.file.*;
public class Flight {
 static Match fight(Basin b,float distance,int weapon){
  Match m=new Match(b,71,0,1);
  Match.Unit a=m.hero,v=m.units[1];a.weapon=weapon;a.yaw=0;
  v.z=a.z+distance;v.x=a.x;v.think=99;
  return m;
 }
 public static void main(String[] args)throws Exception{
  Basin b=new Basin(Files.readAllBytes(Paths.get("assets/basin")));
  for(int site=0;site<9;site++)for(int exit:new int[]{10,1080,2200}){
   Match m=new Match(b,71+site*7121,site,79);m.board();
   for(int n=0;n<4200&&m.flight!=0;n++){
    if(n==exit)m.exitFerry();
    boolean ship=m.flight==1;float oldX=m.hero.x,oldZ=m.hero.z;
    if(m.flight==2)m.moveX=.55f;
    m.tick(1f/60);
    assert m.hero.dist(oldX,oldZ)<(ship?.90f:.28f):"landing snap";
    assert Float.isFinite(m.hero.x)&&m.alt>=0;
   }
   assert m.landing(m.hero.x,m.hero.z):site+" "+exit;
   assert m.flight==0&&m.alive==80&&m.time==0&&m.hero.hp==100;
   assert m.nearest(m.hero,2.7f)!=null;
  }
  for(int id=0;id<4;id++){
   Match m=fight(b,1,id);m.attack(m.hero);
   assert m.units[1].hp==100;
   for(int j=0;j<65;j++)m.contact(m.hero,1f/60);
   assert m.units[1].hp==100-Match.power[id];
  }
  Match m=fight(b,6,1);m.attack(m.hero);assert m.hero.pending==null;
  m.hero.delay=0;m.attack(m.hero,true);assert m.hero.pending!=null;
  for(int i=0;i<60;i++)m.contact(m.hero,1f/60);
  assert m.units[1].hp==69;
  m=fight(b,6,1);m.attack(m.hero,true);m.hero.other=2;m.hero.swap();
  m.contact(m.hero,1);assert m.units[1].hp==100;
  m=fight(b,6,1);m.hero.yaw=0;m.units[1].z=m.hero.z+60;
  m.attack(m.hero,true);assert m.hero.pending==null;
  for(int group:new int[]{1,3,6,9}){
   m=new Match(b,71,0,79);m.hero.leap();float apex=0;m.moveZ=1;
   for(int frame=0;frame<180;frame+=group)for(int i=0;i<group;i++){
    m.tick(1f/60);apex=Math.max(apex,m.hero.jump);assert !b.blocked(m.hero.x,m.hero.z,.38f);
   }
   assert apex>.75f&&apex<1.2f&&m.hero.jump==0&&m.hero.vy==0;
  }
  System.out.println("27 landings, contact events, cancellation and grouped jump ticks passed");
 }
}
