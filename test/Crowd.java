package game.dhara;
import java.nio.file.*;
import java.util.Arrays;

/** Host-only simulation cost sample. No render time or mobile performance inference. */
public class Crowd {
 public static void main(String[] args)throws Exception{
  Basin b=new Basin(Files.readAllBytes(Paths.get("assets/basin")));
  for(int bots:new int[]{15,79,15,79}){
   long[] sample=new long[9*900];int n=0,near=0,items=0,closest=999;
   for(int site=0;site<9;site++){
    Match m=new Match(b,71,site,bots);int contacts=0;
    for(Match.Unit a:m.units)if(a!=m.hero&&a.dist(m.hero.x,m.hero.z)<120)contacts++;
    near+=contacts;closest=Math.min(contacts,closest);items+=m.loot.size();
    for(int k=0;k<900&&!m.over();k++){
     long t=System.nanoTime();m.tick(1f/60);sample[n++]=System.nanoTime()-t;
    }
   }
   Arrays.sort(sample,0,n);
   System.out.println("Host ticks "+n+" rivals "+bots+" us median/p95/p99 "+sample[n/2]/1000+"/"+sample[n*95/100]/1000+"/"+sample[n*99/100]/1000+" loot avg "+items/9+" local minimum "+closest+" avg "+near/9);
  }
 }
}
