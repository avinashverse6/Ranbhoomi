package game.dhara;
import static java.lang.Math.*;
import android.opengl.Matrix;

/** UI-owned state copied into a frame before ownership passes to GL. */
final class Rig {
 static final String[] rides={"Mare","Tusker","Rath"},bots={"Scout","Runner","Elder"};
 static final String[] farBots={"FarScout","FarRunner","FarElder"};
 static final String[] parked={"ParkMare","ParkTusker","ParkRath"};
 static final String[] gear={"gear0","gear1","gear2","gear3","gear4","gear5","gear6","gear7","gear8","gear9","gear10"};
 static final String[] pickups={"pickup0","pickup1","pickup2","pickup3"};
 static final String[] alternate={"AltCrescentArc","Cast","AltBellRise","AltBowDraw"};
 static final String[] action={"CrescentArc","ReedReach","BellRise","BowDraw"};
 static final float[] seats={1.618f,2.728f,1.006f,.76f};
 static class Draw {
  float turnCycle,turnWeight,inflation,coverage,roll;int carry;int diagonal;boolean armor,localArrow,heldArrow,missile,walkLegs,sideLegs;float recoil;String name,clip;float x,y,z,yaw,scale,phase,flash,legs,sx,sz;int item,index,tree;
  void animate(String name,float p,int equipped,int slot){clip=name;phase=p;item=equipped;index=slot;}
 }
 final Draw[] list=new Draw[512];int count,quality,tile,style;
 Match source;boolean camp,surfaces,batch;int fx;
 final float[] view=new float[16];
 float hx,hz,dx,dz,fov,velocityX,velocityZ,leafDepth,glideDepth;
 Rig(){for(int i=0;i<list.length;i++)list[i]=new Draw();}
 Draw add(String name,float x,float y,float z,float yaw,float scale){
  Draw p=list[count++];p.armor=false;p.tree=-1;p.turnWeight=0;p.inflation=1;p.coverage=1;p.roll=0;p.carry=0;p.legs=-1;p.sx=p.sz=0;p.flash=0;p.localArrow=false;p.heldArrow=false;p.missile=false;p.recoil=0;p.name=name;p.x=x;p.y=y;p.z=z;p.yaw=yaw;p.scale=scale;p.clip=null;p.item=-1;p.index=-1;return p;
 }
 boolean visible(float x,float z,float range){
  float a=x-hx,b=z-hz,r=a*a+b*b;
  return r<range*range&&(r<100||a*dx+b*dz+7>.39f*sqrt(r));
 }
 static float bob(float x,float z,float t){return .045f*Match.sinf(t*2.08f+x*.15f+z*.18f);}
 void ride(int k,float x,float y,float z,float yaw,float speed,float clock){
  if(k==3){
   Draw hull=add("Skiff",x,bob(x,z,clock),z,yaw,1);
   hull.roll=1.7f*Match.sinf(1.45f*clock+x*.13f);
   return;
  }
  float ahead=k==2?2.8f:0;
  if(k==2)add("Suncrest",x+ahead*Match.sinf(yaw),y,z+ahead*Match.cosf(yaw),yaw+3.141593f,1);
  String clip=speed<.2f?"Rest":k!=1&&speed>7?"Trot":"Walk";
  if(visible(x,z,32)){
   float size=k==1?2.4f:1.65f;
   for(int j=-1;j<=1;j++){
    float t=ahead+j*size*.42f;
    add("gear8",x+Match.sinf(yaw)*t,y+.052f,z+Match.cosf(yaw)*t,yaw,size);
   }
  }
  if(speed<0&&(x-hx)*(x-hx)+(z-hz)*(z-hz)>36){
   add(parked[k],x+ahead*Match.sinf(yaw),y,z+ahead*Match.cosf(yaw),yaw+3.141593f,1);
   return;
  }
  add(rides[k],x+ahead*Match.sinf(yaw),y,z+ahead*Match.cosf(yaw),yaw+3.141593f,1)
    .animate(clip,clock*(speed>7?1.5f:speed>.2f?.94f:.45f),-1,-1);
 }
 static final class Motion {
  final boolean[] running=new boolean[80],far=new boolean[80],near=new boolean[80];
  final float[] stride=new float[80],lastX=new float[80],lastZ=new float[80];
  final boolean[] tracked=new boolean[80];
  final Pivot feet=new Pivot();
  float lastTravel;
  float close,heading,clock,ground,arm=1,zoom,ridePhase,equip,eye=1.4f;int item=-1;
  long last;Match old;
  final Districts districts;
  final Roofs roofs;
  Motion(Main app){roofs=new Roofs(app.bytes("overhead"));districts=new Districts(app.bytes("placements"));}
  float actionRoom,linger,tallFocus,longFocus,wideFocus,parallax;
  void capture(Rig f,Match g,Hud hud,long now){
   float dt=min(.15f,(now-last)*1e-9f);last=now;
   Match.Unit h=g.hero;
   f.fx=hud.app.profile?hud.app.getIntent().getIntExtra("optics",0):hud.effects;
   f.batch=hud.app.profile?!hud.app.getIntent().getBooleanExtra("singleDraw",false):hud.batch;
   f.style=hud.style;f.source=g;f.count=0;f.hx=h.x;f.hz=h.z;f.quality=hud.quality;f.surfaces=f.quality==2&&(hud.app.profile?hud.app.probe>=15:hud.surfaces);
   f.camp=hud.page==Hud.CAMP||hud.page==Hud.SETTINGS;
   float cruise=g.flight==1?2*g.span/Match.TRIP:0;
   f.velocityX=g.flight==1?cruise*Match.sinf(g.routeYaw):g.flight==2?g.glideX:h.vx;
   f.velocityZ=g.flight==1?cruise*Match.cosf(g.routeYaw):g.flight==2?g.glideZ:h.vz;
   f.tile=Districts.cell(h.x,h.z);
   f.dx=Match.sinf(g.yaw);f.dz=Match.cosf(g.yaw);
   f.leafDepth=f.glideDepth=0;
   if(g!=old){parallax=actionRoom=linger=tallFocus=longFocus=wideFocus=0;java.util.Arrays.fill(tracked,false);java.util.Arrays.fill(stride,0);java.util.Arrays.fill(running,false);java.util.Arrays.fill(far,false);java.util.Arrays.fill(near,false);old=g;feet.tick(0,0,false);lastTravel=0;ground=g.b.floor(h.x,h.z);arm=1;heading=g.yaw;zoom=clock=ridePhase=equip=0;item=h.weapon;}
   if(hud.page==Hud.PLAY||f.camp)clock+=dt;
   if(item!=(h.bare?-1:h.weapon)){item=h.bare?-1:h.weapon;equip=.52f;}
   if(hud.page==Hud.PLAY){equip=max(0,equip-dt);if(h.riding)ridePhase=(1+g.rideCycle-g.lag()*g.rideStep)%1;}
   if(g.flight!=0){
    boolean ship=g.flight==1;
    float y=g.b.floor(h.x,h.z)+g.alt;
    Draw sail=f.add(ship?"Pushpak":"Silk",h.x,y,h.z,ship?g.routeYaw:g.yaw,1);
    if(!ship){
     sail.inflation=g.inflation();
     float cross=g.glideX*f.dz-g.glideZ*f.dx;
     sail.roll=max(-5f,min(5f,cross*.32f))*sail.inflation*min(1,g.alt*.4f);
    }
    if(!ship){
     Draw pilot=f.add("travel",h.x,y,h.z,g.yaw+3.14159f,1);
     // Bank from the harness, settling to level before shoe contact.
     pilot.roll=-.56f*sail.roll;
     if(g.alt<9&&!g.b.wet(h.x,h.z)&&!g.b.blocked(h.x,h.z,.4f)){
      f.add("gear8",h.x,y-g.alt+.045f,h.z,g.yaw,1-.065f*g.alt);
     }
     if(g.approach&&g.alt<5.5f){
      // Unfold before touchdown and match the first grounded recovery sample.
      float t=1-g.alt/5.5f;
      pilot.animate("JumpLand",.45f+.35f*t*t*(3-2*t),-1,0);
     }
     else pilot.animate("Seated",clock*.5f,-1,0);
    }
    for(int i=1;i<g.units.length;i++){
     Match.Unit rival=g.units[i];float t=max(0,1-g.airTime/(7+i%7));
     if(t>0&&rival.dist(h.x,h.z)<62){
      f.add("Silk",rival.x,g.b.floor(rival.x,rival.z)+28*t,rival.z,0,1);
      f.add(bots[i%3],rival.x,g.b.floor(rival.x,rival.z)+28*t,rival.z,0,1).animate("Idle",clock*.5f,-1,i);
     }
    }
    ground=g.b.floor(h.x,h.z);arm=1;heading=g.yaw;
    if(ship){
     f.fov=61;
     Matrix.setLookAtM(f.view,0,h.x-f.dx*14.5f+4*f.dz,y+10,-h.z+f.dz*14.5f+4*f.dx,h.x,y-3,-h.z,0,1,0);
    }else{
     // Ease into the actual follow boom before contact. Blend lens position
     // and sightline separately so the horizon does not swing at the end.
     float t=max(0,min(1,1-g.alt/10));
     t=t*t*(3-2*t);
     float reach=8+(1.58f*Match.cosf(g.pitch)-8)*t;
     float side=.52f*t,up=8.9f+(1.425f+1.58f*Match.sinf(g.pitch)-8.9f)*t;
     float ox=-f.dx*reach+side*f.dz,oz=-f.dz*reach-side*f.dx;
     float drop=.9375f+((float)tan(g.pitch)-.9375f)*t;
     if(t>0){
      float clear=0;
      for(int j=1;j<=24;j++){
       float u=j/24f,x=h.x+u*ox,z=h.z+u*oz;
       float above=y+1.425f+u*(up-1.425f)-g.b.floor(x,z);
       if(above<.16f||above<8&&g.b.blocked(x,z,.18f))break;
       clear=u;
      }
      arm=clear;
      up=1.425f+(up-1.425f)*arm+.89f*max(0,1-arm/.64f);
     }
     float ex=h.x+arm*ox,ez=-h.z-arm*oz;
     // Project the pilot's boots onto the same camera axis used by the lens.
     // Ease out over the last metre. No change to the flight or collision path.
     f.glideDepth=(arm*reach+up*drop)/(float)sqrt(1+drop*drop)*min(1,g.alt);
     f.fov=61-8*t;
     Matrix.setLookAtM(f.view,0,ex,y+up,ez,ex+f.dx,y+up-drop,ez-f.dz,0,1,0);
    }
    return;
   }
   float lag=f.camp?0:g.lag(),shiftX=(g.prevX-h.x)*lag,shiftZ=(g.prevZ-h.z)*lag;
   float shiftY=(g.prevFloor-g.b.floor(h.x,h.z)-h.level)*lag,shiftJump=(g.prevJump-h.jump)*lag;
   float distanceNow=g.travel-lag*h.dist(g.prevX,g.prevZ);
   for(int i=0;i<(f.camp?1:g.units.length);i++){
    Match.Unit u=g.units[i];float d=u.dist(h.x,h.z);
    if(u.hp<=0&&i!=0||i!=0&&!f.visible(u.x,u.z,84))continue;
    float y=g.b.floor(u.x,u.z)+u.level;
    if(d<22&&!u.riding)f.add("gear8",u.x,y+.045f,u.z,u.yaw,u.riding?2.2f:1);
    if(u.riding){
     if(u.mount==3)y=bob(u.x,u.z,clock);
     f.ride(u.mount,u.x,y,u.z,u.yaw,u.speed,clock);
     if(i==0&&u.mount!=3){f.list[f.count-1].phase=ridePhase;f.list[f.count-1].index=80;}
    }
    if(u.inFlight()){
     float t=1-u.event/u.travelWindow(),x=u.originX+t*(u.shotX-u.originX),z=u.originZ+t*(u.shotZ-u.originZ);
     float base=u.originY+(g.b.floor(u.shotX,u.shotZ)+u.level-u.originY)*t;
     // Ease the art away from the sleeve. Keep short effects below the skyline.
     float gap=Match.length(u.shotX-u.originX,u.shotZ-u.originZ);
     float lift=min(3.5f,.43f*gap);
     float height=base+1.18f+lift*t*(1-t);
     if(!u.toss&&gap>.5f){
      float lead=min(.44f,gap*.22f)*(1-t)/gap;
      x+=lead*(u.shotX-u.originX);z+=lead*(u.shotZ-u.originZ);
      height+=.19f*(1-t);
     }
     Draw dart=f.add(u.halo()?"gear9":u.toss?"gear1":"Ash",x,height,z,(float)atan2(u.shotX-u.originX,u.shotZ-u.originZ),1);
     dart.localArrow=i==0&&(u.weapon==3||u.halo());dart.missile=true;dart.phase=t;
     // The local arrow blends from its held pose until phase .4. A separate
     // world-space streak would lead it and cover the other actor up close.
     boolean localBow=i==0&&u.weapon==3&&!u.toss;
     if(!u.toss&&t>.08f&&(!localBow||(gap>4f&&t>=.4f))){
      Draw glint=f.add("Glint",x,height,z,dart.yaw,i==0?1+.27f*Match.sinf(t*3.14159f):1);
      glint.missile=true;glint.phase=t;
     }
    }
    boolean detailed=near[i]=i==0||d<(near[i]?17:15)||(u.attack>0&&d<34);
    float edge=(hud.quality==2?58:hud.quality==1?48:40)+(g.aim?16:0);
    far[i]=!detailed&&d>(far[i]?edge-5:edge);
    boolean moving=u.speed>.12f&&!u.riding;
    running[i]=moving&&!u.low&&u.speed>(running[i]?2.17f:2.62f);
    if(i==0&&g.interpolate&&hud.page==Hud.PLAY){
     running[i]=g.runningPose;
     stride[i]=g.gaitPhase();
    }else if(moving&&tracked[i]&&hud.page==Hud.PLAY){
     float distance=i==0&&g.interpolate?max(0,distanceNow-lastTravel):u.dist(lastX[i],lastZ[i]);
     if(distance<1.8f)stride[i]=(stride[i]+distance/(running[i]?4.86f:1.23f))%1;
    }
    lastX[i]=u.x;lastZ[i]=u.z;tracked[i]=true;
    float face=u.yaw;
    if(i==0){
     if(!g.aim&&moving&&u.attack==0)face=(float)atan2(u.vx,u.vz);
     // Use the shortest arc. Bound abrupt about-faces at sparse render cadence
     // without changing collision or the reticle direction.
     float turn=(float)atan2(sin(face-heading),cos(face-heading));
     float step=turn*(1-(float)exp(-dt*(u.attack>0?30:15)));
     float limit=(u.attack>0||g.aim?29f:11f)*dt;
     float delta=max(-limit,min(limit,step));
     boolean upright=!f.camp&&!u.riding&&u.attack==0&&u.jump==0&&u.settle==0&&!u.low&&hud.page==Hud.PLAY;
     if(moving&&upright)feet.walkOut(dt);
     else feet.tick(delta,dt,!moving&&upright);
     heading+=delta;
     face=f.camp?-.05f:u.riding?u.yaw:heading;
    }
    if(detailed){
     String clip=f.camp?"Idle":u.riding?(u.mount==0?"Saddle":"Seated"):u.attack>0?(u.bare?"FreeHands":u.weapon==9?(u.alternate?"Orbit":"Halo"):u.weapon==10?(u.alternate?"Eclipse":"Crest"):u.toss?"Cast":u.alternate?alternate[u.weapon]:action[u.weapon]):u.jump>0||u.settle>0&&!u.low?"JumpLand":u.low&&!moving?"Crouch":!u.bare&&u.weapon==3?"ArcHold":moving?(running[i]?"Run":"Walk"):"Idle";
     float phase=u.attack>0?u.actionPhase():clip.equals("JumpLand")?(i==0?g.airPose(lag):u.jumpPhase()):u.riding&&i==0&&u.mount!=3?ridePhase:moving?stride[i]:clock*.5f;
     float height=y+u.jump+(u.riding?seats[u.mount]-.37f:0);
     if(u.riding&&u.mount!=3){
      float load=min(1,u.speed*.25f);
      float pulse=ridePhase*12.56637f;
      height+=load*(u.mount==0?.027f:.017f)*Match.sinf(pulse-.36f);
     }
     if(i==0&&equip>0&&u.attack==0&&!u.riding&&u.jump==0&&u.settle==0&&!u.low){
      clip="Equip";phase=1-equip/.52f;
     }
     Draw p=f.add(i==0&&(f.camp||hud.quality==2)?"courier":"travel",u.x,height,u.z,face+3.141593f,1);
     if(u.riding&&u.mount==0&&u.attack==0)p.roll=1.65f*min(1,u.speed*.25f)*Match.sinf(ridePhase*6.283185f);
     if(moving&&u.jump==0&&(u.settle>0||u.attack>0||u.low||clip.equals("ArcHold")||clip.equals("Equip")))p.legs=stride[i];
     if(i==0){p.turnCycle=feet.cycle;p.turnWeight=feet.weight;}
     p.walkLegs=moving&&!running[i];
     p.sideLegs=i==0&&p.walkLegs&&g.lateral&&u.jump==0&&g.interpolate;
     p.diagonal=i==0&&moving&&u.jump==0&&g.interpolate?g.diagonal:0;
     if(p.sideLegs||p.diagonal!=0)p.legs=stride[i];
     if(u.low&&moving&&u.attack==0&&u.jump<=0){clip="LowWalk";phase=stride[i];p.legs=-1;}
     p.armor=u.vest;p.heldArrow=u.heldArrow();p.flash=u.hit*4;p.recoil=u.react;
     if(i==0&&!f.camp&&!u.riding)for(int side=-1;side<=1;side+=2){
      int id=side<0?u.other:u.bare?u.weapon:-1;
      if(id<0)continue;
      float sideX=side*.255f;
      Draw back=f.add(id==0?"Sleeve":gear[id],u.x+sideX*Match.cosf(face)-.295f*Match.sinf(face),
       height+(u.low?.62f:.95f)+(id==3?.25f:0),u.z-sideX*Match.sinf(face)-.295f*Match.cosf(face),face,1);
      back.carry=side;
     }
     p.animate(clip,phase,u.bare||u.riding||(u.toss||u.halo())&&u.attack>0&&u.event<=u.travelWindow()?-1:u.weapon,i);
     p.sx=p.sz=0;
     if(!u.riding&&u.jump<=0&&d<13){
      Basin.Feature room=g.b.gallery(u.x,u.z);
      if(room!=null&&room.steps(u.x,u.z)){
       // North in the survey maps to negative GL Z.
       p.sx=-.8f*room.s;p.sz=-.8f*room.c;
      }else{
      p.sx=max(-.32f,min(.32f,g.b.floor(u.x+.5f,u.z)-g.b.floor(u.x-.5f,u.z)));
      p.sz=max(-.32f,min(.32f,g.b.floor(u.x,u.z-.5f)-g.b.floor(u.x,u.z+.5f)));
      }
     }
     if(d<13&&!u.riding){
      Draw shadow=f.add("shade",u.x,y+.035f,u.z,0,1);
      shadow.item=Math.round(p.yaw*8/(float)PI)&15;
      int bank=u.low?3:!moving?0:running[i]?2:1;
      shadow.phase=bank*8+(Math.round((moving?stride[i]:clock*.5f)*8)&7);
      if(u.level>=3.2f){shadow.sx=shadow.sz=0;} // A flat loft is not a drop to terrain.
      else if(u.level>0){shadow.sx=p.sx;shadow.sz=p.sz;}
      else{
      shadow.sx=max(-.45f,min(.45f,g.b.floor(u.x+1,u.z)-y));
      shadow.sz=max(-.45f,min(.45f,g.b.floor(u.x,u.z-1)-y));
      }
     }
    }else{
     Draw rival=f.add((far[i]?farBots:bots)[i%3],u.x,y,u.z,u.yaw,1);rival.flash=u.hit*4;rival.animate(moving?"Run":"Idle",moving?stride[i]:clock*.5f+i*.37f,-1,i);
     if(d<34)f.add(gear[u.weapon],u.x+.36f*Match.cosf(u.yaw),y+.93f,u.z-.36f*Match.sinf(u.yaw),u.yaw,1);
    }
    if(i==0&&lag>0)for(int j=0;j<f.count;j++){
     Draw node=f.list[j];if(node.missile)continue;
     node.x+=shiftX;node.z+=shiftZ;node.y+=shiftY+(node.clip==null&&node.carry==0?0:shiftJump);
    }
   }
   lastTravel=distanceNow;
   // Renderer-only paired scene. Keep simulation, camera and player untouched.
   Trial run=hud.app.trial;
   if(!f.camp&&((run!=null&&run.phase==6)||(hud.app.profile&&(hud.app.probe==12||hud.app.probe==13)))){
    for(int k=0;k<12;k++){
     float r=43+(k%3)*3,l=(k-5.5f)*2.3f;
     float a=h.x+f.dx*r+f.dz*l,b=h.z+f.dz*r-f.dx*l;
     Draw extra=f.add((hud.app.probe==12?bots:farBots)[k%3],a,g.b.floor(a,b),b,g.yaw,1);
     extra.animate(k%2==0?"Run":"Idle",clock*.5f+k*.21f,-1,-1);
    }
   }
   districts.add(f,h.x,h.z,hud.quality,dt);
   if(!f.camp){
    if(hud.app.profile&&(hud.app.probe==18||hud.app.probe==17))f.add("Aura",h.x,g.b.floor(h.x,h.z),h.z,0,2.4f);
    if(g.wave>0)f.add("Aura",g.pulseX,g.pulseY,g.pulseZ,0,6-9*g.wave);
    int budget=26;
    for(Match.Item it:g.loot)if(it.live&&f.visible(it.x,it.z,it.kind==7?38:22)){
     float floor=g.b.floor(it.x,it.z)+it.level;
     if(it.kind==7){f.ride(it.rank,it.x,floor,it.z,it.rank==3?it.heading:1.1f,-1,clock);continue;}
     if(h.dist(it.x,it.z)<.62f||budget<=0)continue;
     if(it.kind==8)f.add("Ward",it.x,floor,it.z,it.x+it.z,1);
     else if(it.kind<4&&h.dist(it.x,it.z)<12)f.add(pickups[it.kind],it.x,floor+.025f,it.z,it.x+it.z,1);
     else f.add(gear[it.kind],it.x,floor+(it.kind==3?.72f:it.kind<4?.29f:.21f),it.z,it.x+it.z,1.35f);
     budget--;
    }
   }
   float floor=h.riding&&h.mount==3?0:g.b.floor(h.x,h.z)+h.level+shiftY;ground+=(floor-ground)*(1-(float)exp(-dt*16));
   eye+=((h.low?1.12f:h.riding?seats[h.mount]+.7f:1.4f)-eye)*(1-(float)exp(-dt*10));
   float y=max(floor-.16f,ground)+h.jump+shiftJump+eye;
   if(f.camp){
    close+=((hud.portrait?1:0)-close)*(1-(float)exp(-dt*9));
    float offset=-.61f+.44f*close;
    f.fov=43-11*close;
    Matrix.setLookAtM(f.view,0,h.x+offset,y+.13f+.14f*close,-h.z-2.89f+1.71f*close,h.x+offset,y-.48f+.63f*close,-h.z,0,1,0);
    return;
   }
   zoom+=((g.aim?1:0)-zoom)*(1-(float)exp(-dt*14));float field=h.riding?58:53;
   // Tall held silhouettes need more headroom during zoom. Blend across swaps
   // without changing reticle direction or the collision volume.
   boolean tall=!g.comparison&&!h.riding&&!h.bare&&h.weapon==3;
   boolean equipped=!g.comparison&&!h.riding&&!h.bare;
   float blend=1-(float)exp(-dt*12);
   tallFocus+=((tall?1:0)-tallFocus)*blend;
   longFocus+=((equipped&&(h.weapon==1||h.weapon==10)?1:0)-longFocus)*blend;
   wideFocus+=((equipped&&h.weapon==2?1:0)-wideFocus)*blend;
   f.fov=field-(field-36-8*(tallFocus+wideFocus)-12*longFocus)*zoom;
   y+=.11f*tallFocus*zoom;
   if(!h.riding)y-=(g.comparison?.47f:-.025f)*(1-zoom);
   float shoulder=h.riding?(h.mount==0?.79f:.46f):g.comparison?.46f+.20f*(1-zoom):.40f+.12f*(1-zoom);
   // Don't pump the camera between consecutive animations. Keep the
   // equipped silhouette clear of the backpack, then ease to the idle view.
   linger=h.attack>0?.38f:max(0,linger-dt);
   float space=h.riding?0:!h.bare&&(h.weapon==3||h.weapon==1&&!g.comparison)?1:linger>0?.80f:0;
   actionRoom+=(space-actionRoom)*(1-(float)exp(-dt*(space>actionRoom?8:4)));
   if(!g.comparison)shoulder+=.195f*actionRoom*(1-zoom);
   float dx=f.dx,dz=f.dz,length=h.riding?(h.mount==0?4.7f:6.8f)-zoom*1.9f:g.comparison?2.87f-zoom*.92f:1.58f+.48f*actionRoom-zoom*.17f+longFocus*(.19f+.25f*zoom);
   // Bound the projected shoulder offset as the aim FOV narrows.
   // At 36 degrees the old fixed offset pushed the torso toward the HUD.
   if(!g.comparison&&!h.riding)
    shoulder=min(shoulder,length*(float)tan(f.fov*PI/360)*(.68f+.075f*actionRoom));
   // Additional parallax for the drawn silhouette. Obstruction tests below
   // still shorten the entire arm, including the eased lateral shift.
   shoulder+=tallFocus*(.17f+.04f*zoom);
   // Open a lateral sightline only for a nearby on-screen actor. Never move
   // the world, character sockets or game aim. Suppress this in precision view.
   float spaceForRival=0;
   if(tall)for(int n=1;n<g.units.length;n++){
    Match.Unit other=g.units[n];if(other.hp<=0)continue;
    float east=other.x-h.x,north=other.z-h.z,along=east*dx+north*dz;
    if(along>.2f&&along<4.6f&&abs(east*dz-north*dx)<.85f&&abs(other.level-h.level)<1.6f&&g.visible(h,other.x,other.z))
     spaceForRival=max(spaceForRival,min(1,(4.6f-along)*.5f));
   }
   parallax+=(spaceForRival-parallax)*(1-(float)exp(-dt*6));
   float lateral=(.515f+.044f*zoom)*parallax*tallFocus;
   shoulder+=lateral;
   float back=length*Match.cosf(g.pitch),ox=-dx*back+shoulder*dz,oz=-dz*back-shoulder*dx,oy=length*Match.sinf(g.pitch),k=0;
   Basin.Feature interior=g.b.gallery(h.x,h.z);
   for(int j=1;j<=24;j++){
    float t=j/24f,x=h.x+shiftX+t*ox,z=h.z+shiftZ+t*oz;
    if((h.level>0&&g.b.gallery(x,z)!=interior)||g.b.blocked(x,z,.18f)||g.b.floor(x,z)+.16f>y+t*oy)break;
    k=t;
   }
   if(h.riding&&k>0){
    // Check the sightline to the upper torso, not only the ground footprint.
    // Anchor below the eaves. Trace to the actual lens height including
    // its top margin. Do not lift the camera back through a detected roof.
    float anchor=min(y,floor+seats[h.mount]+.37f);
    oy+=y-anchor;
    y=anchor;
    float safe=roofs.limit(h.x+shiftX,y,h.z+shiftZ,ox,oy+.23f,oz,k);
    if(safe<k)k=max(0,safe-.32f/length);
   }
   // When a stairwell collapses the boom, bring the lens over the pack.
   float narrow=h.riding?0:max(0,1-min(k,arm)/(g.comparison?.45f:.64f));
   y+=.89f*narrow;
   // Lift above the shoulders when a wall leaves less than a body width.
   if(!h.riding&&min(k,arm)*length<.95f){
    float lift=min(1,(.95f-min(k,arm)*length)/.55f);
    y=max(y,floor+1.36f+.78f*lift);
   }
   // Keep the lens below the loft slab when the player looks down indoors.
   if(interior!=null&&!interior.steps(h.x,h.z)&&!h.riding){
    float ceiling=floor+(h.level<.1f?2.91f:2.68f);
    y=min(y,ceiling);
    if(oy>0)oy=min(oy,(ceiling-y)/max(.02f,k));
   }
   f.fov+=g.comparison?13*narrow*(1-zoom):18*narrow;
   arm=k<arm?k:arm+(k-arm)*(1-(float)exp(-7*dt));
   float x=h.x+shiftX+arm*ox,z=h.z+shiftZ+arm*oz;
   if(h.riding){
    f.leafDepth=max(0,arm*length-.32f);
    float squeeze=max(0,1-arm*length/2.55f);
    if(squeeze>0){
     float lift=.72f*squeeze;
     float headroom=roofs.limit(x,y+arm*oy,z,0,lift+.14f,0,1);
     y+=max(0,headroom*(lift+.14f)-.14f);
    }
    f.fov+=squeeze*12;
    narrow=squeeze;
   }
   float converge=lateral*arm/(length+1.70f);
   // A short camera roll only. Never change the view ray, input or body.
   float kick=hud.kick&&g.ping>1.10f&&!h.riding&&hud.page==Hud.PLAY?
     Pivot.pulse(1.3f-g.ping)*(1-narrow):0;
   Matrix.setLookAtM(f.view,0,x,y+arm*oy,-z,x+dx-dz*converge,y+arm*oy-(float)tan(g.pitch)-.28f*narrow*(1-zoom),-z-dz-dx*converge,dz*kick,1,dx*kick);
  }
 }
}
