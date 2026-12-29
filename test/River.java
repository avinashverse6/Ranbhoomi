package game.dhara;
import java.nio.file.*;
public class River{
 public static void main(String[] args)throws Exception{
  Basin b=new Basin(Files.readAllBytes(Paths.get("assets/basin")));
  Match g=new Match(b,71,0,79);int n=0;
  for(Match.Item boat:g.loot)if(boat.kind==7&&boat.rank==3){
   n++;Match.Unit h=g.hero;h.x=boat.x;h.z=boat.z;g.take(h,boat);
   assert h.riding&&h.mount==3&&!boat.live;
   for(int i=0;i<260;i++){
    g.walk(h,i<28?0:1,1,false,1f/60);
    assert g.afloat(h.x,h.z,h.yaw);
    if(i==27)assert h.dist(boat.x,boat.z)>.5f;
   }
   g.dismount();assert boat.live&&!h.riding&&h.dist(boat.x,boat.z)<2;
   assert g.afloat(boat.x,boat.z,boat.heading);
  }
  assert n==24;
  for(int[] bridge:Basin.bridges)assert !g.afloat(bridge[0],bridge[1],0);
  System.out.println("River hull sweeps, mooring and exits "+n);
 }
}
