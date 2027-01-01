package game.dhara;
import java.nio.file.*;
public class Resonance {
 public static void main(String[] args)throws Exception{
  Basin b=new Basin(Files.readAllBytes(Paths.get("assets/basin")));
  Match g=new Match(b,71,0,3);
  Match.Unit h=g.hero,t=g.units[1],up=g.units[2],far=g.units[3];
  assert !g.resonate();
  g.take(h,new Match.Item(h.x,h.z,5,0));
  g.take(h,new Match.Item(h.x,h.z,8,0));
  g.take(h,new Match.Item(h.x,h.z,2,0));
  h.swap();assert h.other==2&&h.vest&&h.shield==30;
  g.hurt(h,20,t);assert Math.abs(h.hp-92.8f)<.01&&Math.abs(h.shield-22.8f)<.01;
  g.hurt(h,5,null);assert Math.abs(h.hp-87.8f)<.01;
  h.riding=true;h.mount=1;assert !g.resonate();
  h.mount=2;h.energy=10;assert !g.resonate();h.energy=100;
  t.x=up.x=h.x;t.z=up.z=h.z+.25f;up.level=3.2f;far.x=h.x+8;
  g.moveX=.7f;assert g.resonate()&&g.moveX==.7f&&g.pulseHits==1;
  assert h.energy==78&&t.hp==82&&up.hp==100&&far.hp==100;
  g.cart=new Match.Item(h.x,h.z,7,2);g.dismount();assert !h.riding;
  h.riding=true;assert !g.resonate();
  Match.Unit bow=new Match.Unit(0,0,3);bow.attack=.78f;
  boolean released=false;
  for(int frame=70;frame>=0;frame--){
   bow.event=frame*.01f;
   assert !(bow.heldArrow()&&bow.inFlight());
   assert (bow.heldArrow()||bow.inFlight())==(frame>0);
   if(bow.inFlight())released=true;
   if(released)assert !bow.heldArrow();
  }
  assert released;
  h.cancel();h.bare=false;h.weapon=3;h.riding=false;
  h.attack=h.span();h.event=Match.BOW_CONTACT;
  int count=g.soundSerial;
  for(int i=0;i<48;i++){
   g.contact(h,1f/60);
   assert g.soundSerial==count+(h.heldArrow()?0:1);
   if(h.inFlight())assert g.cue==6;
  }
  assert g.soundSerial==count+1;
  h.event=Match.BOW_CONTACT;h.cancel();g.contact(h,1f/60);
  assert g.soundSerial==count+1;
  System.out.println("Pulse, steering state, equipment and cooldown OK");
 }
}
