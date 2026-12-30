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
  Match range=new Match(b,71,0,79);
  for(int kind:new int[]{9,10}){
   assert range.loot.stream().filter(p->p.kind==kind).count()==9;
   for(boolean variant:new boolean[]{true,false}){
    Match g=fight(b,1.9f,0);Match.Unit h=g.hero;
    g.take(h,new Match.Item(h.x,h.z,kind,1));
    assert h.weapon==kind&&h.other==0&&!h.riding;
    h.delay=0;g.perform(h,false,variant);assert h.pending!=null;
    float wait=h.event;
    g.contact(h,wait-.1f);assert h.inFlight()==(kind==9&&!variant);
    g.contact(h,.11f);assert g.impactSequence==1&&g.soundSerial==1&&g.cue==kind;
    g.contact(h,.1f);assert g.impactSequence==1;
    h.swap();assert h.other==kind&&h.weapon==0;
   }
  }
  int horses=0;
  for(Match.Item item:range.loot)if(item.kind==7&&item.rank==0){
   horses++;assert !b.blocked(item.x,item.z,1.25f)&&!b.wet(item.x,item.z);
  }
  assert horses>=30;System.out.println("Clear pasture horses "+horses);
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
  float worst=0;
  for(int i=0;i<27;i++){
   Match g=new Match(b,1347+i*1103,i%9,79);g.board();
   float[] goal=Basin.sites[i%9];
   g.mark(999,999);assert !g.guided;
   g.mark(goal[0],goal[1]);assert g.guided;
   for(int t=0;t<10800&&g.flight!=0;t++){
    if(t==(i/9)*1020)g.exitFerry();
    boolean ship=g.flight==1;
    float x=g.hero.x,z=g.hero.z;
    g.tick(1f/60);
    assert g.hero.dist(x,z)<(ship?.90f:.405f);
   }
   float miss=g.hero.dist(goal[0],goal[1]);worst=Math.max(worst,miss);
   assert g.flight==0&&g.alive==80&&g.landing(g.hero.x,g.hero.z)&&miss<28:i+" "+miss;
  }
  Match pin=new Match(b,71,0,79);pin.board();pin.mark(-350,-186);pin.exitFerry();
  pin.moveX=.7f;pin.tick(1f/60);assert !pin.guided;
  System.out.println("Guided arrival 27 checks, worst clearance adjustment "+worst);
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
  for(int id=0;id<4;id++){
   m=fight(b,1,id);Match.Unit h=m.hero;h.other=(id+1)%4;
   h.arrows=0;h.holster();h.delay=0;m.attack(h);
   assert h.bare&&h.pending!=null&&!h.heldArrow()&&!h.inFlight();
   m.contact(h,1);assert m.units[1].hp==88&&h.weapon==id&&h.arrows==0;
   h.holster();h.delay=0;h.arrows=2;m.perform(h,id==1,id!=1);
   assert h.pending!=null&&h.attack>0&&h.arrows==(id==3?1:2);
   h.holster();m.contact(h,1);assert m.units[1].hp==88;
   h.swap();assert !h.bare&&h.weapon==(id+1)%4&&h.other==id;
  }
  // A single slow renderer callback can consume all 15 ticks, including
  // the event and the entire old 220ms diagnostic feedback timer.
  for(boolean variant:new boolean[]{false,true}){
   Match g=fight(b,1.9f,3);Match.Unit archer=g.hero;
   archer.arrows=3;g.perform(archer,false,variant);
   float prior=0;boolean swapped=false;
   for(int tick=0;tick<46;tick++){
    boolean held=archer.heldArrow();
    archer.attack-=1f/60;g.contact(archer,1f/60);
    float phase=archer.actionPhase();
    assert phase>=prior;prior=phase;
    if(held&&!archer.heldArrow()){
     assert archer.inFlight()&&Math.abs(phase*49-32)<1;swapped=true;
    }
   }
   assert swapped;
  }
  Match stalled=fight(b,1.9f,2);
  Match.Unit actor=stalled.hero;
  stalled.units[1].tx=stalled.units[1].x;stalled.units[1].tz=stalled.units[1].z;
  stalled.attack(actor);assert actor.pending!=null;
  stalled.advance(53333334L,false);stalled.advance(233333333L,false);
  stalled.advance(250000000L,false);
  assert stalled.impactSequence==0;
  stalled.advance(250000000L,false);
  assert stalled.impactSequence==1&&stalled.ping>0;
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
