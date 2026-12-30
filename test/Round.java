package game.dhara;
import java.nio.file.*;
public class Round {
 public static void main(String[] args)throws Exception{
  Basin b=new Basin(Files.readAllBytes(Paths.get("assets/basin")));
  for(int site=0;site<9;site++){
   Match g=new Match(b,71,site,79);
   assert g.units.length==80&&g.alive==80&&g.loot.size()>550;
   int local=0;
   for(int i=1;i<80;i++)if(g.hero.dist(g.units[i].x,g.units[i].z)<120)local++;
   assert local>=3:site+" near "+local;
   Match pace=new Match(b,71,site,79);for(int tick=0;tick<23*60;tick++)pace.tick(1f/60);System.out.println("Site "+site+" alive at 23s "+pace.alive);assert pace.alive>=40;
   for(Match.Unit a:g.units)assert !b.blocked(a.x,a.z,.38f)&&!b.wet(a.x,a.z);
   for(Match.Item p:g.loot)assert !b.blocked(p.x,p.z,.38f)&&b.wet(p.x,p.z)==(p.kind==7&&p.rank==3);
   Match.Unit h=g.hero;g.take(h,g.nearest(h,2.78f));assert h.weapon==3&&h.other==0;
   h.swap();assert h.weapon==0&&h.other==3;
   h.hp=30;h.remedy();h.leap();g.tick(.02f);assert h.jump>0;
   for(int i=0;i<110;i++)g.tick(.016667f);
   assert h.hp==77&&h.meds==0;
   Match.Item cart=g.loot.get(1);h.x=cart.x;h.z=cart.z;g.take(h,cart);assert h.riding;
   g.moveZ=1;g.tick(.04f);assert h.speed>0;g.dismount();assert !h.riding&&cart.live;
   for(int type=0;type<3;type++){
    Match.Item ride=null;for(Match.Item p:g.loot)if(p.kind==7&&p.rank==type){ride=p;break;}
    assert ride!=null;h.x=ride.x;h.z=ride.z;g.take(h,ride);assert h.riding&&h.mount==type;for(int frame=0;frame<90;frame++){g.walk(h,.52f,1,false,1f/60);assert !b.blocked(h.x,h.z,.95f)&&!b.wet(h.x,h.z);}g.dismount();assert ride.live&&!h.riding;
   }

  }
  Match g=new Match(b,17,0,1);
  Match.Unit a=g.units[1];a.z=g.hero.z+1;a.x=g.hero.x;
  g.yaw=0;g.fire=true;
  g.tick(1f/60);assert g.impactSequence==0;for(int n=0;n<12;n++)g.tick(1f/60);assert g.impactSequence>0;
  for(int j=0;j<200&&!g.over();j++)g.tick(1f/60);
  assert g.won()&&g.hero.kills==1;
  int wins=0,loss=0,kills=0;
  for(int bots:new int[]{5,15,30,79})for(int seed=0;seed<(bots==79?24:12);seed++){
   g=new Match(b,seed*4159+31,seed%3,bots);
   Match.Unit h=g.hero;
   g.board();
   for(int f=0;f<1200&&g.flight!=0;f++){
    if(f==250+seed*5)g.exitFerry();
    g.tick(1f/60);
   }
   assert g.flight==0&&g.landing(h.x,h.z);
   g.take(h,g.nearest(h,2.7f));
   for(int tick=0;tick<340*60&&!g.over();tick++){
    if(seed!=0&&tick%8==0){
     float dx=g.cx-h.x-Math.min(180,g.radius*.68f),dz=g.cz-h.z;
     float direction=(float)Math.atan2(dx,dz),near=70;
     g.yaw=direction;g.fire=false;g.sprint=true;
     for(Match.Unit u:g.units)if(u!=h&&u.hp>0&&h.dist(u.x,u.z)<near&&g.visible(h,u.x,u.z)){
      near=h.dist(u.x,u.z);g.yaw=(float)Math.atan2(u.x-h.x,u.z-h.z);g.fire=true;
     }
     if(h.hp<54)h.remedy();if(h.weapon==3&&h.arrows==0)h.swap();
     if(g.fire&&near<53&&h.dist(g.cx,g.cz)<g.radius-18)direction=g.yaw+2.2f;
     for(int j=0;j<12;j++){
      float candidate=direction+(j%2==0?1:-1)*((j+1)/2)*.51f;
      if(!b.blocked(h.x+Match.sinf(candidate),h.z+Match.cosf(candidate),.46f)&&g.fits(h,h.x+.16f*Match.sinf(candidate),h.z+.16f*Match.cosf(candidate))){direction=candidate;break;}
     }
     g.moveX=Match.sinf(direction-g.yaw);g.moveZ=Match.cosf(direction-g.yaw);
    }
    g.tick(1f/60);
    if(tick%60==0)for(Match.Unit u:g.units)assert !b.blocked(u.x,u.z,.38f);
   }
   int alive=0;
   for(Match.Unit u:g.units){if(u.hp>0)alive++;if(u!=h)kills+=u.kills;}
   assert g.over()&&g.alive==alive;if(g.won())wins++;else loss++;
   System.out.println(bots+" rivals, seed "+seed+", "+(int)g.time+" sec, won "+g.won());
  }
  assert wins>0&&loss>0&&kills>0;System.out.println("Full matches: "+wins+" wins "+loss+" losses, bot eliminations "+kills);
 }
}
