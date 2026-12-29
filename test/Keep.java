package game.dhara;
import java.nio.file.*;
import static java.lang.Math.*;
public class Keep {
 public static void main(String[] args)throws Exception{
  Basin b=new Basin(Files.readAllBytes(Paths.get("assets/basin")));
  Match g=new Match(b,71,0,79);Match.Unit h=g.hero;
  for(int i=1;i<80;i++)g.units[i].hp=0;
  for(int angle:new int[]{55,255,325}){
   double a=toRadians(angle),x=cos(a),z=sin(a);
   for(int offset=-4;offset<=4;offset++){
    int n=0;
    for(int i=0;i<=260;i++){
     double r=77-i*.1;
     float u=(float)(-543+x*r-z*offset),v=(float)(421+z*r+x*offset);
     if(i>0&&!g.fits(h,u,v))n++;
     h.x=u;h.z=v;
    }
    assert n==0:"Gate "+angle+" lane "+offset;
   }
   System.out.println("Bastion gate "+angle+" clear across 9 lanes");
  }
 }
}
