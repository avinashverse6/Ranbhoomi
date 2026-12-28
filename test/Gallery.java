package game.dhara;
import java.nio.file.*;
public class Gallery {
 public static void main(String[] args)throws Exception{
  Basin b=new Basin(Files.readAllBytes(Paths.get("assets/basin")));
  assert b.galleries.size()>0;int complete=0;
  for(Basin.Feature f:b.galleries)for(int rate:new int[]{60,20,10,5})for(boolean player:new boolean[]{false,true}){
   Match g=new Match(b,71,0,1);Match.Unit a=g.units[player?0:1];
   a.x=f.x;a.z=f.z;
   boolean rose=false,returned=false;
   for(int i=0;i<1500;i++){
    if(!g.upstairs(a)){returned=rose;break;}
    if(f.steps(a.x,a.z)&&Math.abs(f.north(a.x,a.z))<1.8f){
     float rise=b.level(a.x-f.s*.1f,a.z+f.c*.1f,a.level)-b.level(a.x+f.s*.1f,a.z-f.c*.1f,a.level);
     assert Math.abs(rise-.16f)<.001;
    }
    float old=a.level;
    g.walk(a,a.tx-a.x,a.tz-a.z,false,player?1f/rate:Math.min(.08f,1f/rate));
    assert Math.abs(old-a.level)<(rate==60?.17f:.17f+4f/rate);
    if(a.level>3.19f){
     rose=true;
     assert !g.fits(a,f.X(0,-f.d),f.Z(0,-f.d));
    }
   }
   assert rose&&returned&&a.level==0&&a.meds==2:f.x+" "+f.z+" player "+player+" path "+a.path+" uv "+f.east(a.x,a.z)+" "+f.north(a.x,a.z)+" meds "+a.meds;
   complete++;
  }
  System.out.println("Gallery traversals with loot "+complete);
 }
}
