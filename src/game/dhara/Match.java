package game.dhara;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.Random;
import static java.lang.Math.*;

/** Fixed-step local survival simulation. Coordinates in metres, yaw in radians. */
final class Match {
 static final String[] names={"Crescent","Thorn","Gada","Reed bow","Remedy","Vest","Quiver","Suncrest","Ward","Chakram","Tabar"};
 static boolean equipable(int id){return id>=0&&id<4||id==9||id==10;}
 static final float[] reach={2.8f,4.1f,2.6f,78,0,0,0,0,0,34,2.95f};
 static final float[] cooldown={.48f,.81f,1.02f,1.08f,0,0,0,0,0,1.34f,.86f};
 static final float BOW_CONTACT=.70f;
 static final float[] duration={.46f,.68f,.86f,.78f,0,0,0,0,0,.94f,.76f};
 static final float[] power={26,36,48,34,0,0,0,0,0,24,37};
 static final class Unit {
  float x,z,yaw,hp=100,energy=100,speed,delay,attack,jump,vy,hit,heal,think,tx,tz,stuck;
  float level,settle;int path;
  float jumpPhase(){
   if(jump>0||vy>0)return min(.80f,max(0,(5-vy)*.08f));
   return min(.998f,1-settle*(.2f/.15f));
  }
  void vertical(float dt){
   if(jump==0&&vy==0){settle=max(0,settle-dt);return;}
   jump=max(0,jump+vy*dt);vy=jump>0?vy-dt*14:0;
   settle=jump==0?.15f:0;
  }
  Basin.Feature stair;
  boolean toss,bare,alternate;
  void holster(){
   if(riding||heal>0)return;
   cancel();bare=!bare;delay=max(delay,.26f);
  }
  Unit pending;
  float event,originX,originZ,originY,react,amount;
  void cancel(){pending=null;alternate=toss=false;attack=event=0;}
  float travelWindow(){return halo()?.42f:toss?.39f:.27f;}
  boolean halo(){return !bare&&weapon==9&&!alternate;}
  boolean inFlight(){return !bare&&(toss||weapon==3||halo())&&event>0&&event<=travelWindow();}
  // Key 32 is the last extended silhouette in both 50-key clips.
  // Match the visual release to the same event that exchanges held/loose art.
  float actionPhase(){
   float t=min(.998f,max(0,1-attack/span()));
   if(bare||weapon!=3)return t;
   float handoff=(BOW_CONTACT-travelWindow())/span(),peak=32f/49;
   return t<handoff?t*peak/handoff:peak+(t-handoff)*(1-peak)/(1-handoff);
  }
  boolean heldArrow(){return !bare&&weapon==3&&attack>0&&event>travelWindow();}
  float span(){return bare?.52f:toss?.96f:duration[weapon];}
  float recovery(){return bare?.61f:weapon==10&&alternate?1.14f:weapon==9&&alternate?.98f:toss?1.46f:cooldown[weapon];}
  float shotX,shotZ;
  float motionTime,vx,vz,review,oldX,oldZ,detour,turn;
  int mount,weapon,other=-1,rank,otherRank,meds=1,kills,arrows=18,target=-1;
  float shield;boolean vest,low,riding;
  Unit(float x,float z,int w){this.x=x;this.z=z;weapon=w;}
  float dist(float px,float pz){return length(px-x,pz-z);}
  void swap(){
   if(other<0)return;
   cancel();bare=false;int v=weapon;weapon=other;other=v;v=rank;rank=otherRank;otherRank=v;delay=max(delay,.24f);
  }
  void remedy(){if(meds>0&&hp<100&&heal<=0)heal=1.75f;}
  void leap(){if(!low&&!riding&&energy>=15&&jump==0&&vy==0){vy=5;energy-=15;}}
 }
 static final class Item {
  float x,z,level,heading;int kind,rank;boolean live=true;
  Item(float x,float z,int k,int rank){this.x=x;this.z=z;kind=k;this.rank=rank;}
 }
 static float length(float x,float z){return (float)sqrt(x*x+z*z);}
 static float sinf(float a){return (float)sin(a);}
 static float cosf(float a){return (float)cos(a);}
 final Basin b;
 final Random rng;
 final ArrayList<Item> loot=new ArrayList<>();
 // One-based links leave zero as the empty sentinel. The loot list only
 // appends. Relocated vehicles and the landing cache invalidate the index.
 final int[] heads=new int[32*32];
 int[] links=new int[1280];
 int indexed;
 static int bucket(float x){return max(0,min(31,(int)((x+1000)*.016f)));}
 void relocate(Item p,float x,float z){
  p.x=x;p.z=z;indexed=0;Arrays.fill(heads,0);
 }
 void syncLoot(){
  if(loot.size()>links.length)links=Arrays.copyOf(links,max(loot.size(),links.length*2));
  while(indexed<loot.size()){
   Item p=loot.get(indexed);int cell=bucket(p.x)+32*bucket(p.z);
   links[indexed]=heads[cell];heads[cell]=++indexed;
  }
 }
 final Unit[] units;final Unit hero;
 int alive,seed;float cx,cz,radius=1600,time,accum;
 float pingX,pingZ,ping;
 int impactSequence;boolean eliminated;
 float moveX,moveZ,yaw,pitch=.264f,markX,markZ;
 boolean aim,fire,sprint,marked;
 Item cart;
 Match(Basin b,int seed,int site,int bots){
  this.b=b;this.seed=seed;rng=new Random(seed);
  units=new Unit[1+bots];alive=units.length;
  float[] centre=Basin.sites[rng.nextInt(100)<50?2:0];cx=centre[0];cz=centre[1];
  for(int i=0;i<units.length;i++){
   float[] p=Basin.sites[(site+i)%9];
   if(i==1)p=Basin.sites[site];
   float r=i==0?0:i==1?72:i<9?16:i<28?48+(i*31)%68:132+(i*47)%195;
   Item point=clear(p[0]+r*sinf(i*2.4f),p[1]+r*cosf(i*2.4f),0,0);
   units[i]=new Unit(point.x,point.z,i%4);units[i].think=(i%17)*.016f;
   units[i].motionTime=-(i%9)/60f;
  }
  hero=units[0];if(site==0)yaw=(float)PI;
  loot.add(new Item(hero.x,hero.z,3,1));
  loot.add(clear(hero.x-4,hero.z-5,7,0));
  int caravan=0;
  for(float[] p:Basin.sites){
   for(int i=0;i<21;i++)loot.add(clear(p[0]+rng.nextInt(73)-36,p[1]+rng.nextInt(73)-36,i==14?9:i==16?10:i%7,grade()));
   loot.add(clear(p[0]+10,p[1]-10,7,++caravan%3));
   loot.add(clear(p[0]-9,p[1]+7,8,0));
  }
  for(int x=-950;x<1000;x+=68)for(int z=-950;z<1000;z+=68)
   if(b.sample(x,z,true)>12)loot.add(clear(x+rng.nextInt(31)-15,z+rng.nextInt(31)-15,rng.nextInt(7),grade()));
  for(ArrayList<Basin.Feature> group:b.grid)for(Basin.Feature f:group)
   if(f.kind==6&&b.near(f.x,f.z)==group)loot.add(clear(f.x,f.z,rng.nextInt(7),2));
  // Seed-independent outer pasture mounts. Avoid interiors and existing vehicles.
  for(float[] town:Basin.sites)for(int j=0;j<5;j++){
   float angle=j*1.256637f+town[1]*.013f;
   float radius=85+28*(j%3);
   Item horse=clear(town[0]+radius*sinf(angle),town[1]+radius*cosf(angle),7,0);
   if(b.gallery(horse.x,horse.z)!=null||b.wet(horse.x,horse.z)||b.blocked(horse.x,horse.z,1.25f))continue;
   boolean open=true;
   for(Item i:loot)if(i.kind==7&&length(i.x-horse.x,i.z-horse.z)<34){open=false;break;}
   if(open)loot.add(horse);
  }
  // Find the first navigable water near each bank without advancing match RNG.
  for(int z:new int[]{-700,-580,-430,-310,-210,-50,80,210,330,470,550,650})
   for(int side:new int[]{-1,1})for(int j=240;j>=-240;j-=2){
    float x=side*j;
    if(!afloat(x,z,0)||!afloat(x,z+4,0)||!afloat(x,z-4,0))continue;
    loot.add(new Item(x,z,7,3));break;
   }
  for(Basin.Feature f:b.galleries){
   Item prize=new Item(f.X(0,2.55f),f.Z(0,2.55f),4,3);prize.level=3.2f;loot.add(prize);
  }
 }
 int stepSerial,soundSerial,cue;float hoof,rideCycle,rideStep;boolean veteran;
 boolean relaxed,lostToCircle,comparison;
 int pickups;
 float deployment;
 float inflation(){float t=min(1,deployment/.87f);return t*t*(3-2*t);}
 int flight;float pathX,pathZ,airTime,alt,fall,glideX,glideZ,routeYaw;
 float span,cruise;
 static final float TRIP=36;
 void board(){
  routeYaw=yaw=(float)((seed&65535)*Math.PI/32768);
  span=940;
  while(span>660&&Math.min(b.sample(span*sinf(yaw),span*cosf(yaw),true),
      b.sample(-span*sinf(yaw),-span*cosf(yaw),true))<25)span-=5;
  flight=1;hero.x=-span*sinf(yaw);hero.z=-span*cosf(yaw);
  cruise=b.floor(hero.x,hero.z)+34;alt=34;
 }
 // A chart pin selects a destination, never a spawn. Leave steering manual
 // unless explicitly marked on the flight map. Keep the original safety search.
 boolean guided,shorePin;
 // Prefer a nearby bank over the old radial retreat towards map centre.
 // At most 48 rings; check water cheaply before the collision query.
 boolean bank(float x,float z){
  for(int ring=1;ring<=48;ring++){
   float r=ring*3;
   for(int i=0;i<32;i++){
    float angle=(i+(ring%2)*.5f)*.19634954f;
    float u=x+r*cosf(angle),v=z+r*sinf(angle);
    if(abs(u)>=970||abs(v)>=970||b.wet(u,v)||!landing(u,v))continue;
    landX=u;landZ=v;return true;
   }
  }
  return false;
 }
 void mark(float x,float z){
  if(abs(x)>=970||abs(z)>=970||b.sample(x,z,true)<=8)return;
  shorePin=flight!=0&&!approach&&b.wet(x,z)&&bank(x,z);
  marked=true;markX=shorePin?landX:x;markZ=shorePin?landZ:z;
  guided=flight!=0&&!approach;
 }
 void exitFerry(){
  if(flight!=1)return;
  deployment=0;flight=2;glideX=5*sinf(routeYaw);glideZ=5*cosf(routeYaw);
 }
 boolean landing(float x,float z){
  if(b.blocked(x,z,.75f)||b.wet(x,z)||b.gallery(x,z)!=null)return false;
  float h=b.floor(x,z);
  for(Basin.Feature f:b.near(x,z))if(f.kind==6&&f.u(x,z)<f.w+1&&f.v(x,z)<f.d+1)return false;
  for(int i=1;i<units.length;i++)if(units[i].dist(x,z)<1.45f)return false;
  return abs(h-b.floor(x+.5f,z))<.42f&&abs(h-b.floor(x,z+.5f))<.42f;
 }
 boolean approach;
 float landX,landZ;
 void fly(float dt){
  airTime+=dt;
  if(flight==1){
   float step=span*(2*min(1,airTime/TRIP)-1);
   hero.x=pathX+step*sinf(routeYaw);hero.z=pathZ+step*cosf(routeYaw);
   float floor=b.floor(hero.x,hero.z);
   float ahead=b.floor(hero.x+32*sinf(routeYaw),hero.z+32*cosf(routeYaw));
   cruise+=min(1,dt*2)*(34+(floor+ahead)*.5f-cruise);
   alt=max(17,cruise-floor);
   if(airTime>=TRIP)exitFerry();return;
  }
  deployment+=dt;
  if(guided&&(moveX*moveX+moveZ*moveZ>.0256f||approach||airTime>150))guided=false;
  if(guided){
   float gap=hero.dist(markX,markZ);
   if(gap>1.5f){
    float rate=min(24f,gap*1.6f)/gap;
    float dx=(markX-hero.x)*rate,dz=(markZ-hero.z)*rate;
    glideX+=(dx-glideX)*min(1,dt*4);
    glideZ+=(dz-glideZ)*min(1,dt*4);
    float world=b.floor(hero.x,hero.z)+alt;
    hero.x+=glideX*dt;hero.z+=glideZ*dt;
    float floor=b.floor(hero.x,hero.z);
    float ahead=b.floor(hero.x+glideX*.65f,hero.z+glideZ*.65f);
    float target=max(floor,ahead)+min(27,13+gap*.20f);
    world+=max(-6.5f*dt,min(9*dt,(target-world)*dt*2));
    alt=max(12,world-floor);
    fall=0;
    return;
   }
   guided=false;glideX=glideZ=0;
  }
  float alpha=min(1,dt*3);
  glideX+=alpha*(15*(moveX*cosf(yaw)+moveZ*sinf(yaw))-glideX);
  glideZ+=alpha*(15*(moveZ*cosf(yaw)-moveX*sinf(yaw))-glideZ);
  float x=hero.x+glideX*dt,z=hero.z+glideZ*dt;
  if(!approach&&abs(x)<970&&abs(z)<970&&b.sample(x,z,true)>8){
   alt=max(10,alt+b.floor(hero.x,hero.z)-b.floor(x,z));hero.x=x;hero.z=z;}
  // Smooth final flare while retaining the touchdown and cruise limits.
  float flare=max(0f,min(1f,(alt-1.5f)/3f));
  fall=min(2.8f+3.7f*flare*flare*(3-2*flare),fall+dt*8);
  boolean steering=!approach;
  if(!approach&&alt<11){
   // Commit to a clear touchdown without moving the player to the search result.
   if(b.wet(hero.x,hero.z))approach=bank(hero.x,hero.z);
   for(int i=0;!approach&&i<=1800;i++){
    float r=i==0?0:.18f*(1+i/12),a=i*2.4f;
    float u=hero.x+r*cosf(a),v=hero.z+r*sinf(a);
    if(landing(u,v)){landX=u;landZ=v;approach=true;break;}
   }
   if(!approach&&!b.wet(hero.x,hero.z))approach=bank(hero.x,hero.z);
   if(!approach){for(int j=1;j<=200;j++){
     float t=1-j*.005f;
     if(landing(hero.x*t,hero.z*t)){landX=hero.x*t;landZ=hero.z*t;approach=true;break;}
    }}
  }
  if(approach){
   float gap=hero.dist(landX,landZ),blend=min(1,dt*11/max(.001f,gap));
   // Never apply two horizontal displacements in the handoff tick.
   if(!steering){hero.x+=(landX-hero.x)*blend;hero.z+=(landZ-hero.z)*blend;}
   fall=min(fall,alt*11/max(.001f,gap));
  }
  alt=max(0,alt-fall*dt);
  if(alt<=.001f&&approach&&hero.dist(landX,landZ)<.01f){
   hero.x=landX;hero.z=landZ;alt=0;
   flight=0;hero.yaw=yaw;hero.settle=.15f;
   relocate(loot.get(0),hero.x,hero.z);
   for(int k=0;k<3;k++)loot.add(clear(hero.x+3*k-3,hero.z+3,k,1));
  }
 }
 int grade(){int r=rng.nextInt(100);return r<55?0:r<83?1:r<96?2:3;}
 Item clear(float x,float z,int kind,int rank){
  for(int i=0;i<3000;i++){
   float r=i*.13f,a=i*2.4f,u=x+sinf(a)*r,v=z+cosf(a)*r;
   if(!b.blocked(u,v,kind==7?1.25f:.54f)&&!b.wet(u,v))return new Item(u,v,kind,rank);
  }
  return new Item(-350,-186,kind,rank);
 }
 boolean over(){return alive<=1||hero.hp<=0;}
 boolean won(){return alive==1&&hero.hp>0;}
 boolean visible(Unit a,float x,float z){
  float d=a.dist(x,z),h=b.floor(a.x,a.z)+1.42f,end=b.floor(x,z)+1.22f;
  for(float k=.55f;k<d;k+=.64f){
   float u=a.x+(x-a.x)*k/d,v=a.z+(z-a.z)*k/d;
   if(b.blocked(u,v,.09f)||b.floor(u,v)>h+(end-h)*k/d)return false;
  }
  return true;
 }
 boolean useful(Unit a,Item p){
  if(!p.live||abs(p.level-a.level)>.55f||p.kind==8&&a.shield>0||p.kind==4&&a.meds>=4||p.kind==5&&a.vest||p.kind==6&&a.arrows>=48)return false;
  if(p.kind==a.weapon)return p.rank>a.rank;
  if(p.kind==a.other)return p.rank>a.otherRank;
  return a==hero||p.kind!=7&&(!equipable(p.kind)||a.other<0);
 }
 int nearby(Item[] items){
  java.util.Arrays.fill(items,null);int n=0;
  if(hero.riding)return 0;
  for(Item p:loot){
   float d=hero.dist(p.x,p.z);
   if(d>=2.78f||!useful(hero,p)||!visible(hero,p.x,p.z))continue;
   int j=n;
   while(j>0&&hero.dist(items[j-1].x,items[j-1].z)>d){
    if(j<items.length)items[j]=items[j-1];j--;
   }
   if(j<items.length)items[j]=p;
   n=min(items.length,n+1);
  }
  return n;
 }
 Item nearest(Unit a,float limit){
  syncLoot();int winner=-1;
  int x0=bucket(a.x-limit),x1=bucket(a.x+limit),z0=bucket(a.z-limit),z1=bucket(a.z+limit);
  for(int z=z0;z<=z1;z++)for(int x=x0;x<=x1;x++)
   for(int i=heads[z*32+x]-1;i>=0;i=links[i]-1){
    Item p=loot.get(i);
    if(!useful(a,p))continue;
    float d=a.dist(p.x,p.z);
    if((d<limit||d==limit&&i<winner)&&visible(a,p.x,p.z)){winner=i;limit=d;}
   }
  return winner<0?null:loot.get(winner);
 }
 boolean afloat(float x,float z,float angle){
  for(int j=-1;j<=1;j++){
   float u=x+j*1.42f*sinf(angle),v=z+j*1.42f*cosf(angle);
   if(!b.wet(u,v)||b.sample(u,v,false)>-.29f||b.blocked(u,v,.79f))return false;
   if(!b.wet(u+.69f*cosf(angle),v-.69f*sinf(angle))||
      !b.wet(u-.69f*cosf(angle),v+.69f*sinf(angle)))return false;
  }
  return true;
 }
 void dismount(){
  if(cart==null)return;
  if(hero.mount==3){
   for(int j=0;j<12;j++){
    float dir=hero.yaw+(1+j/2*.14f)*(j%2==0?1:-1);
    float x=hero.x+1.87f*sinf(dir),z=hero.z+1.87f*cosf(dir);
    if(b.blocked(x,z,.42f)||b.bridge(x,z)||b.floor(x,z)>.56f||!visible(hero,x,z))continue;
    relocate(cart,hero.x,hero.z);cart.heading=hero.yaw;cart.live=true;
    cart=null;hero.riding=false;hero.x=x;hero.z=z;hero.vx=hero.vz=hero.speed=0;
    interpolate=false;return;
   }
   return;
  }
  Item exit=clear(hero.x,hero.z,7,0);
  for(int i=0;i<12;i++){
   float a=i*.524f+hero.yaw,x=hero.x+2.45f*cosf(a),z=hero.z+2.45f*sinf(a);
   if(!b.blocked(x,z,1.3f)&&!b.wet(x,z)){exit.x=x;exit.z=z;break;}
  }
  relocate(cart,exit.x,exit.z);cart.live=true;cart=null;hero.riding=false;
 }
 void take(Unit a,Item p){
  if(p==null||abs(p.level-a.level)>.55f||!p.live||a.dist(p.x,p.z)>2.8||!visible(a,p.x,p.z)||a.riding)return;
  if(p.kind==a.weapon||p.kind==a.other){
   if(!useful(a,p))return;
   if(p.kind==a.weapon)a.rank=p.rank;else a.otherRank=p.rank;
  }else if(equipable(p.kind)){
   if(a.other<0){a.other=a.weapon;a.otherRank=a.rank;}
   else {Item dropped=new Item(a.x,a.z,a.weapon,a.rank);dropped.level=a.level;loot.add(dropped);}
   a.cancel();a.bare=false;a.weapon=p.kind;a.rank=p.rank;a.delay=.24f;
  }else if(p.kind==4){if(a.meds>=4)return;a.meds++;}
  else if(p.kind==5){if(a.vest)return;a.vest=true;}
  else if(p.kind==8){if(a.shield>0)return;a.shield=30;}
  else if(p.kind==6){if(a.arrows>=48)return;a.arrows=min(48,a.arrows+12);}
  else {if(a!=hero)return;
   if(p.rank==3){
    if(!afloat(p.x,p.z,p.heading))return;
    a.yaw=yaw=p.heading;
   }else if(b.blocked(p.x,p.z,1.21f)||b.wet(p.x,p.z))return;
   a.x=p.x;a.z=p.z;a.attack=a.vx=a.vz=0;a.mount=p.rank;a.cancel();a.riding=true;a.low=false;a.jump=a.vy=a.settle=0;cart=p;}
  if(a==hero&&p.kind!=7)pickups++;
  p.live=false;
 }
 float wave,pulseX,pulseZ,pulseY,recharge;
 int pulseHits;
 boolean resonate(){
  if(over()||flight!=0||!hero.riding||hero.mount!=2||recharge>0||hero.energy<22||hero.heal>0)return false;
  hero.energy-=22;recharge=5;wave=.6f;pulseHits=0;
  pulseX=hero.x;pulseZ=hero.z;pulseY=b.floor(pulseX,pulseZ);
  for(Unit u:units){
   if(u==hero||u.hp<=0||hero.dist(u.x,u.z)>6||abs(u.level-hero.level)>.55f||
     abs(b.floor(u.x,u.z)-pulseY)>1.4f||!visible(hero,u.x,u.z))continue;
   u.react=.24f;hurt(u,18,hero);pulseHits++;
  }
  return true;
 }
 void hurt(Unit a,float damage,Unit source){
  if(a.hp<=0)return;
  if(source!=null){if(a==hero)damage*=relaxed?.68f:veteran?1.12f:1;a.hit=.25f;if(a.vest)damage*=.72f;
   float block=min(a.shield,damage*.5f);damage-=block;a.shield-=block;
  }
  damage=min(damage,a.hp);
  a.hp=max(0,a.hp-damage);
  if(source==hero){pingX=a.x;pingZ=a.z;ping=1.3f;hero.amount=damage;impactSequence++;eliminated=a.hp<=0;}
  if(a.hp>0)return;
  if(a==hero)lostToCircle=source==null;
  alive--;if(source!=null)source.kills++;
  int first=loot.size();loot.add(new Item(a.x,a.z,a.weapon,a.rank));loot.add(new Item(a.x,a.z,4,0));
  if(a.vest)loot.add(new Item(a.x,a.z,5,0));
  for(int i=first;i<loot.size();i++)loot.get(i).level=a.level;
 }
 void attack(Unit a){attack(a,false);}
 void attack(Unit a,boolean toss){perform(a,toss,false);}
 void perform(Unit a,boolean toss,boolean alternate){
  if(a.hp<=0||toss&&(a.weapon!=1||a.bare))return;
  if(a.delay>0||a.heal>0||a.riding||!a.bare&&a.weapon==3&&a.arrows<=0)return;
  a.alternate=alternate;a.toss=toss;a.originX=a.x;a.originZ=a.z;a.originY=b.floor(a.x,a.z)+a.level;
  int id=a.bare?0:a.weapon;if(id==3)a.arrows--;
  float dx=sinf(a.yaw),dz=cosf(a.yaw),best=a.bare?1.42f:toss?27:id==9&&alternate?2.35f:reach[id];
  Unit victim=null;
  for(Unit u:units)if(u!=a&&u.hp>0&&abs(u.level-a.level)<.75f){
   float d=a.dist(u.x,u.z);
   if(d>best||(dx*(u.x-a.x)+dz*(u.z-a.z))<d*((id==3||a.halo()||toss)?(a==hero&&aim?.996f:.965f):-.15f)||!visible(a,u.x,u.z))continue;
   victim=u;best=d;
  }
  a.delay=a.recovery()*(a==hero?1:veteran?1.25f:1.45f);a.attack=a.span();
  a.event=id==9?(alternate?.34f:.79f):id==10?(alternate?.52f:.39f):toss?.73f:id==3?BOW_CONTACT:id==2?.54f:id==1?.33f:.19f;
  if(a!=hero&&id==3&&rng.nextFloat()<.38f)victim=null;
  a.shotX=victim==null?a.x+dx*best:victim.x;a.shotZ=victim==null?a.z+dz*best:victim.z;
  a.pending=victim;
 }
 void contact(Unit a,float dt){
  if(a.event<=0)return;
  // Play the local string cue on the visual handoff, not on impact.
  float before=a.event;
  a.event-=dt;
  boolean bow=!a.bare&&a.weapon==3;
  if(a==hero&&bow&&before>a.travelWindow()&&a.event<=a.travelWindow()){
   soundSerial++;cue=6;
  }
  if(a.event>0)return;
  if(a==hero&&!bow){soundSerial++;cue=a.bare?2:a.weapon>=9?a.weapon:3+a.weapon;}
  Unit v=a.pending;a.pending=null;
  if(v==null||v.hp<=0||abs(v.level-a.level)>.8f||!visible(a,v.x,v.z))return;
  if(!a.bare&&(a.toss||a.weapon==3||a.halo())){
   if(v.dist(a.shotX,a.shotZ)>2.25f)return;
  }else if(a.dist(v.x,v.z)>(a.bare?1.42f:a.weapon==9?2.35f:reach[a.weapon])+.75f)return;
  v.react=a.bare?.43f:a.weapon==2?1.2f:a.toss?.95f:.72f;
  hurt(v,a.bare?12:(a.toss?31:a.weapon==9&&a.alternate?29:a.weapon==10&&a.alternate?42:power[a.weapon])*(1+.13f*a.rank)*(a==hero?1:.59f),a);
 }
 boolean fits(Unit a,float x,float z){
  if(a==hero)for(int i=1;i<units.length;i++){
   Unit other=units[i];if(other.hp<=0)continue;
   float r=a.riding?1.45f:.71f;
   if(abs(other.x-x)<r&&abs(other.z-z)<r&&other.dist(x,z)<r&&other.dist(x,z)<other.dist(a.x,a.z))return false;
  }
  if(a!=hero&&hero.dist(x,z)<.71f&&hero.dist(x,z)<hero.dist(a.x,a.z))return false;
  if(a.riding&&a.mount==3)return afloat(x,z,a.yaw);
  float pad=a.riding?(a.mount==1?1.2f:.95f):.38f;
  if(!b.floorStep(a.x,a.z,a.level,x,z,pad))return false;
  if(b.blocked(x,z,pad)||a.riding&&b.wet(x,z))return false;
  float distance=a.dist(x,z);
  if(distance<.0001f&&!a.riding)return true;
  float rise=abs(b.floor(x,z)-b.floor(a.x,a.z));
  if(rise>.56f&&!b.bridge(a.x,a.z)&&!b.bridge(x,z))return false;
  if(rise>distance*(a.riding?.62f:1.04f)&&rise<.24f){
   float dx=(x-a.x)/distance*.48f,dz=(z-a.z)/distance*.48f;
   if(abs(b.sample(x+dx,z+dz,false)-b.sample(x-dx,z-dz,false))>(a.riding?.67f:1.04f))return false;
  }
  if(a.riding){
   float reach=a.mount==2?2.65f:a.mount==1?1.12f:.76f;
   float forwardX=sinf(a.yaw),forwardZ=cosf(a.yaw);
   for(float t=-.68f;t<reach;t+=.40f)if(b.blocked(x+t*forwardX,z+t*forwardZ,pad*.74f))return false;
   // The mare's face reaches 1.636 m in its longest baked pose. A narrow
   // final probe covers the muzzle without widening the rider or changing combat.
   if(a.mount==0&&b.blocked(x+1.44f*forwardX,z+1.44f*forwardZ,.27f))return false;
  }
  return true;
 }
 void walk(Unit a,float x,float z,boolean fast,float dt){
  float m=length(x,z);
  if(m>1){x/=m;z/=m;}
  boolean run=m>.12&&fast&&a.energy>1&&!a.low&&a.heal<=0&&!a.riding;
  a.energy=min(100,max(0,a.energy+dt*(run?-7:6)));
  boolean boat=a.riding&&a.mount==3;
  float v=boat?8.5f:(a.riding?(a.mount==1?6:a.mount==2?12:13):run?(a==hero&&!comparison?5.95f:6.75f):a.low?1.85f:(a==hero&&!comparison?3.74f:4.58f))*(b.wet(a.x,a.z)?.52f:1);
  if(a.riding&&m>.13f){
   float steer=(float)atan2(x,z)-a.yaw;
   float delta=(float)atan2(sin(steer),cos(steer));
   float oldYaw=a.yaw;
   float turn=dt*(boat?1.63f:3.8f);a.yaw+=max(-turn,min(turn,delta));
   if(!fits(a,a.x,a.z))a.yaw=oldYaw;
   v*=.3f+.7f*max(0,cosf(delta));
   x=sinf(a.yaw)*min(1,m);z=cosf(a.yaw)*min(1,m);
  }
  if(a==hero){
   float ease=1-(float)exp(-dt*(boat?2.2f:a.riding?7:comparison?(m>.12?13:20):m>.12?10:15));
   a.vx+=(x*v-a.vx)*ease;a.vz+=(z*v-a.vz)*ease;
   if(m<.01&&length(a.vx,a.vz)<.06f)a.vx=a.vz=0;
   v=max(.001f,length(a.vx,a.vz));x=a.vx/v;z=a.vz/v;
  }
  float ox=a.x,oz=a.z;
  int steps=max(1,(int)ceil(v*dt/.18f));float d=dt*v/steps;
  for(int i=0;i<steps;i++){
   float px=a.x+x*d,pz=a.z+z*d;
   if(fits(a,px,pz)){a.x=px;a.z=pz;}
   else if(a==hero){
    if(fits(a,px,a.z))a.x=px;
    if(fits(a,a.x,pz))a.z=pz;
   }else{
    float theta=(float)atan2(x,z);int sign=((int)a.stuck%4<2)?1:-1;
    for(int j=1;j<=6;j++){
     px=a.x+sinf(theta+j*.43f*sign)*d;pz=a.z+cosf(theta+j*.43f*sign)*d;
     if(fits(a,px,pz)){a.x=px;a.z=pz;break;}
    }
    a.stuck+=dt/steps;
   }
   a.level=b.level(a.x,a.z,a.level);
  }
  a.speed=a.dist(ox,oz)/dt;
  if(a==hero){a.vx=(a.x-ox)/dt;a.vz=(a.z-oz)/dt;}
 }
 void route(Unit a){
  a.tx=cx;a.tz=cz;
  float sign=signum(cx);int[] gate=null;float min=Float.MAX_VALUE;
  for(int[] p:Basin.bridges){
   float cost=a.dist(p[0],p[1])+length(p[0]-cx,p[1]-cz);
   if(cost<min){min=cost;gate=p;}
   if(abs(a.z-p[1])<3.25&&abs(a.x-p[0])<61){a.tx=p[0]+sign*63;a.tz=p[1];return;}
  }
  if(a.x*cx<0&&sign*(a.x-gate[0])<0){a.tx=gate[0]-sign*60;a.tz=gate[1];}
 }
 static final float[][] stops={{0,-2.65f},{-2.2f,-2.65f},{-2.2f,2.65f},{0,2.55f},{-2.2f,2.65f},{-2.2f,-2.65f},{0,-2.65f},{0,-3.38f}};
 boolean upstairs(Unit a){
  Basin.Feature f=a.stair;
  if(f==null){
   f=b.gallery(a.x,a.z);
   if(f==null||a.dist(f.x,f.z)>1.5||a.level!=0||time>100||a.meds>=4)return false;
   boolean available=false;
   for(Item p:loot)if(p.live&&p.level>3&&a.dist(p.x,p.z)<5){available=true;break;}
   if(!available)return false;
   a.stair=f;a.path=0;
  }
  for(;a.path<stops.length;a.path++){
   float[] q=stops[a.path];
   a.tx=f.X(q[0],q[1]);a.tz=f.Z(q[0],q[1]);
   if(a.dist(a.tx,a.tz)>.23f)return true;
   if(a.path==3)take(a,nearest(a,.9f));
  }
  a.stair=null;return false;
 }
 void decide(Unit a,int index){
  if(a.weapon==3&&a.arrows==0&&a.other>=0)a.swap();
  a.target=-1;float d=time<45?23+time*.68f:time<120?57:102;
  for(int j=0;j<units.length;j++){
   Unit u=units[j];if(u==a||u.hp<=0||abs(u.level-a.level)>.75f)continue;
   float range=a.dist(u.x,u.z);
   if(!(a.weapon==3&&a.arrows==0)&&range<d&&(!u.low||range<36)&&(u!=hero||time>(relaxed?36:veteran?14:24)||range<(relaxed?9:veteran?21:15))&&visible(a,u.x,u.z)){a.target=j;d=range;}
  }
  if(a.hp<56&&d>12)a.remedy();
  if(a.dist(cx,cz)>radius-26||a.dist(cx,cz)>145&&time>86&&d>42){
   a.target=-1;route(a);return;
  }
  if(a.target>=0){
   Unit u=units[a.target];a.tx=u.x;a.tz=u.z;
   if(a.other>=0&&((d>7&&a.other==3&&a.arrows>0)||(a.weapon==3&&(d<3||a.arrows==0))))a.swap();
   return;
  }
  Item p=time<85?nearest(a,54):null;
  if(p!=null){a.tx=p.x;a.tz=p.z;if(a.dist(p.x,p.z)<2.6)take(a,p);}
  else if(time<70){float t=index*1.83f;a.tx=a.x+15*sinf(t);a.tz=a.z+15*cosf(t);}
  else if(a.dist(cx,cz)>140)route(a);
  else {float t=index*2.37f+time*.032f;a.tx=cx+min(90,radius*.44f)*sinf(t);a.tz=cz+min(90,radius*.44f)*cosf(t);}
 }
 long debt;
 // Phase in cycles measured from left mid-support. Visual only.
 float supportPhase,phaseStep;boolean runningPose,backpedal,lateral;int diagonal;
 float gaitPhase(){
  return (1+supportPhase-lag()*phaseStep+(runningPose?.10f:.275f))%1;
 }
 float prevX,prevZ,prevFloor,prevJump,prevAirPose,travel;
 float airPose(float lag){
  float phase=hero.jumpPhase();
  if(hero.jump==0&&hero.settle==0)return phase;
  return phase+(prevAirPose-phase)*lag;
 }
 boolean interpolate;
 int advance(long elapsed,boolean freeze){
  debt+=min(250000000L,max(0L,elapsed))*60;
  int steps=0;
  while(debt>=1000000000L){
   if(freeze&&time>=2){debt=0;interpolate=false;break;}
   prevX=hero.x;prevZ=hero.z;prevFloor=b.floor(prevX,prevZ)+hero.level;prevJump=hero.jump;
   prevAirPose=hero.jump>0||hero.vy!=0||hero.settle>0?hero.jumpPhase():0;
   int air=flight;
   tick(1f/60);steps++;debt-=1000000000L;
   float delta=hero.dist(prevX,prevZ);
   interpolate=air==0&&delta<.32f;
   phaseStep=rideStep=0;
   int oldDiagonal=diagonal;diagonal=0;
   if(!aim||hero.low||hero.riding||hero.jump>0||hero.speed<=.12f)lateral=false;
   if(interpolate&&hero.riding&&hero.mount!=3){
    rideStep=hero.speed<.2f?.45f/60:delta/(hero.mount==1?3.05f:hero.speed>7?5.2f:2.4f);
    rideCycle=(rideCycle+rideStep)%1;
   }
   if(interpolate&&hero.riding&&(hero.mount==0||hero.mount==2)){
    hoof+=delta;
    if(hoof>=2.6f){hoof-=2.6f;stepSerial++;}
   }
   if(interpolate&&hero.jump==0&&!hero.riding){
    travel+=delta;
    runningPose=!hero.low&&hero.speed>(runningPose?2.17f:2.62f);
    if(prevJump==0&&hero.speed>.12f){
     phaseStep=delta/(runningPose?4.86f:1.23f);
     // Camera-locked reverse travel. Retain the planted leg on reversal;
     // hysteresis prevents direction chatter while sliding along scenery.
     float along=(hero.x-prevX)*sinf(hero.yaw)+(hero.z-prevZ)*cosf(hero.yaw);
     backpedal=aim&&along < -delta*(backpedal?.32f:.55f);
     if(backpedal)phaseStep=-phaseStep;
     float cross=(hero.x-prevX)*cosf(hero.yaw)-(hero.z-prevZ)*sinf(hero.yaw);
     lateral=aim&&!hero.low&&!runningPose&&abs(cross)>delta*(lateral?.81f:.91f);
     if(lateral)phaseStep=cross/.76f;
     else if(aim&&!hero.low&&abs(cross)>delta*(oldDiagonal==0?.44f:.36f)&&abs(along)>delta*.38f){
      diagonal=cross*along>=0?1:-1;
      phaseStep=(along+diagonal*cross)/(runningPose?4.16f:1.36f);
     }
     float next= supportPhase+phaseStep;
     if(floor(2*supportPhase)!=floor(2*next))stepSerial++;
     supportPhase=next<0?next+1:next%1;
    }
   }
  }
  return steps;
 }
 float lag(){return interpolate?1-debt*1e-9f:0;}
 void tick(float dt){
  if(over()||dt<=0)return;
  if(flight!=0){fly(dt);return;}
  wave=max(0,wave-dt);recharge=max(0,recharge-dt);
  ping=max(0,ping-dt);time+=dt;radius=time<45?1600:time<245?1600-(time-45)*7.2f:max(0,160-(time-245)*2);

  for(int i=0;i<units.length&&!over();i++){
   Unit a=units[i];if(a.hp<=0)continue;
   a.delay=max(0,a.delay-dt);a.hit=max(0,a.hit-dt);a.attack=max(0,a.attack-dt);
   contact(a,dt);
   if(a.heal>0&&(a.heal-=dt)<=0){a.meds--;a.hp=min(100,a.hp+47);}
   if(a.dist(cx,cz)>radius||radius==0)hurt(a,dt*(radius==0?30:time<245?1.75f:7),null);
   if(a.hp<=0)continue;
   if(i==0){
    a.vertical(dt);
    if(!a.riding)a.yaw=yaw;
    walk(a,moveX*cosf(yaw)+moveZ*sinf(yaw),moveZ*cosf(yaw)-moveX*sinf(yaw),sprint,dt);
    if(fire)attack(a);
   }else{
    float distance=a.dist(hero.x,hero.z);
    a.motionTime+=dt;
    float interval=distance>170?.20f:distance>55?.10f:.05f;
    if(a.motionTime+.00001f<interval)continue;
    float elapsed=a.motionTime;a.motionTime=0;
    if(upstairs(a)){
     a.target=-1;a.yaw=(float)atan2(a.tx-a.x,a.tz-a.z);
     walk(a,a.tx-a.x,a.tz-a.z,false,min(.08f,elapsed));continue;
    }
    a.think-=elapsed;
    if(a.think<=0){decide(a,i);a.think=distance>170?.8f:distance>55?.36f:.18f;}
    Unit u=a.target>=0?units[a.target]:null;
    if(u!=null&&a.weapon==3&&a.arrows==0){u=null;a.think=0;}
    if(u!=null&&u.hp>0){a.tx=u.x;a.tz=u.z;}
    a.yaw=(float)atan2(a.tx-a.x,a.tz-a.z);
    if(u!=null&&u.hp>0&&a.dist(u.x,u.z)<reach[a.weapon]*.94&&visible(a,u.x,u.z)){attack(a);a.speed=0;}
    else {
     a.review-=elapsed;
     if(a.review<=0){
      if(a.dist(a.oldX,a.oldZ)<1.1f&&a.dist(a.tx,a.tz)>4&&a.level==0){
       a.detour=1.25f;a.turn=a.turn==0?(i%2==0?1:-1):-a.turn;
      }
      a.oldX=a.x;a.oldZ=a.z;a.review=2.5f;
     }
     if(a.detour>0){
      a.detour-=elapsed;
      float side=a.yaw+a.turn*1.36f;
      walk(a,sinf(side),cosf(side),false,elapsed);
     }else walk(a,a.tx-a.x,a.tz-a.z,a.dist(a.tx,a.tz)>30,elapsed);
    }
   }
  }

 }
}
