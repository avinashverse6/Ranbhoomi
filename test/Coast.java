package game.dhara;
import java.nio.file.*;
import java.util.Random;
/** Independent of lobby coordinates. Pins include shoreline and obstacle cases. */
public class Coast {
 public static void main(String[] args)throws Exception{
  Basin b=new Basin(Files.readAllBytes(Paths.get("assets/basin")));
  Match sample=new Match(b,71,0,79);
  sample.board();sample.mark(-10*2000f/456,159*2000f/456);
  assert sample.shorePin&&sample.guided&&sample.landing(sample.markX,sample.markZ);
  System.out.println("Test shore "+sample.markX+" "+sample.markZ);
  Random rng=new Random(461);
  float worst=0,travel=0,redirect=0;int manual=0,pinned=0,banks=0;
  for(int n=0;n<512;n++){
   Match g=new Match(b,rng.nextInt(),0,79);
   g.board();assert !g.guided;
   int jump=rng.nextInt(2161);
   boolean pin=(n%2)==0;
   if(pin){
    for(int attempt=0;attempt<512&&!g.guided;attempt++){
     float px=rng.nextFloat()*1940-970,pz=rng.nextFloat()*1940-970;
     g.mark(px,pz);
     if(g.guided)redirect=Math.max(redirect,Match.length(px-g.markX,pz-g.markZ));
    }
    assert g.guided;pinned++;if(g.shorePin){banks++;assert g.landing(g.markX,g.markZ);}
   }else manual++;
   for(int tick=0;tick<10800&&g.flight!=0;tick++){
    if(tick==jump)g.exitFerry();
    if(!pin&&g.flight==2){g.moveX=(float)Math.sin(n);g.moveZ=(float)Math.cos(n);}
    float x=g.hero.x,z=g.hero.z;boolean glide=g.flight==2;
    float open=g.inflation();g.tick(1f/60);
    assert g.inflation()>=open&&g.inflation()<=1;
    if(glide)travel=Math.max(travel,g.hero.dist(x,z));
   }
   assert g.flight==0&&g.alt==0&&g.alive==80&&g.landing(g.hero.x,g.hero.z):n;
   assert g.hero.settle>0&&g.inflation()==1;
   if(!pin)assert Match.length(g.moveX,g.moveZ)>.99f;
   if(pin)worst=Math.max(worst,g.hero.dist(g.markX,g.markZ));
  }
  System.out.println("Free "+manual+" pinned "+pinned+" shore "+banks+" worst pin error "+worst+" max redirect "+redirect+" max glide step "+travel);
  assert banks>0&&travel<.405f&&worst<28;
 }
}
