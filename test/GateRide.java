package game.dhara;
import java.nio.file.*;
public class GateRide {
 public static void main(String[] args)throws Exception{
  Basin b=new Basin(Files.readAllBytes(Paths.get("assets/basin")));
  int count=0;
  for(int side:new int[]{-1,1})for(int lane=-1;lane<=1;lane++)for(int rate:new int[]{60,20,10,5}){
   Match g=new Match(b,71,0,5);Match.Unit h=g.hero;
   h.x=-353.2f+lane*2.69f;h.z=-196-side*5;
   h.riding=true;h.mount=0;h.yaw=side==1?0:(float)Math.PI;
   // The south-east approach starts inside the surveyed market stall.
   if(lane==1&&side==1){assert !g.fits(h,h.x,h.z);continue;}
   for(int i=0;i<rate;i++)g.walk(h,0,side,false,1f/rate);
   float progress=(h.z+196)*side;
   if(lane==0)assert progress>2:"blocked center "+progress;
   else{
    assert progress>=-3.4f&&progress<=-2.972f:"pier clearance "+progress;
    // The mount can still pivot away from contact.
    for(int i=0;i<rate;i++)g.walk(h,1,0,false,1f/rate);
    assert Math.abs(h.x-(-353.2f+lane*2.69f))>.6f:"stuck "+rate;
   }
   count++;
  }
  System.out.println("Gate ride passages and pier approaches "+count);
 }
}
