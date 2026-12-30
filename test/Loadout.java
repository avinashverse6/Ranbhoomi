package game.dhara;
import java.nio.file.*;
public class Loadout{
 public static void main(String[] args)throws Exception{
  Basin b=new Basin(Files.readAllBytes(Paths.get("assets/basin")));
  Match g=new Match(b,71,0,79);Match.Unit h=g.hero;
  Match.Item[] options=new Match.Item[3];
  assert g.nearby(options)>0&&options[0].kind==3;
  g.take(h,options[0]);assert h.weapon==3&&h.other==0;
  Match.Item same=new Match.Item(h.x,h.z,0,3);
  g.take(h,same);assert h.otherRank==3&&h.weapon==3&&h.other==0&&!same.live;
  same=new Match.Item(h.x,h.z,0,1);g.take(h,same);assert same.live&&h.otherRank==3;
  Match.Item prize=new Match.Item(h.x,h.z,2,2);prize.level=3.2f;
  g.take(h,prize);assert prize.live;prize.level=0;g.take(h,prize);
  assert h.weapon==2&&h.other==0&&h.otherRank==3&&g.pickups==3;
  Match.Unit a=g.units[1];a.weapon=3;a.other=2;a.arrows=0;g.decide(a,1);assert a.weapon==2;
  g.veteran=true;g.hurt(h,30,a);assert h.hp>66&&h.hp<67;
  h.hp=100;g.veteran=false;
  g.relaxed=true;g.hurt(h,30,a);assert h.hp>79&&h.hp<80;
  g.hurt(h,100,null);assert g.over()&&g.lostToCircle&&!g.won();
  System.out.println("Loadout, difficulty, floor separation and result passed");
 }
}
