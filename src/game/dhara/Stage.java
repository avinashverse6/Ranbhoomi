package game.dhara;
import com.google.android.filament.gltfio.*;
import static java.lang.Math.*;

/** Mesh and animation pools are bounded even when all rivals converge. */
final class Stage {
 final Main app;
 Courier player,heavy,light;
 boolean visible(Match g,float x,float z,float range){
  if(!app.light())return true;
  float dx=x-g.hero.x,dz=z-g.hero.z,dd=dx*dx+dz*dz;
  if(dd>range*range)return false;
  float front=dx*Match.sinf(g.yaw)+dz*Match.cosf(g.yaw);
  return dd<100||front+7>.46f*Math.sqrt(dd);
 }
 final String[] names={"Mare","Tusker","Rath"};
 final FilamentAsset[] mounts=new FilamentAsset[3];
 final boolean[] displayed=new boolean[3];
 final float[] seat={1.618f,2.728f,1.006f};
 void ride(int k,float x,float y,float z,float yaw,float speed){
  if(displayed[k])return;
  displayed[k]=true;
  if(mounts[k]==null)mounts[k]=app.load(names[k]);
  FilamentAsset a=mounts[k];
  float ahead=k==2?2.8f:0;
  app.place(a.getRoot(),x+ahead*Match.sinf(yaw),y,z+ahead*Match.cosf(yaw),180+(float)toDegrees(yaw),1);
  Animator anim=a.getInstance().getAnimator();
  int clip=speed<.2f?0:k==1||speed>7?1:2;
  anim.applyAnimation(clip,clock%anim.getAnimationDuration(clip));anim.updateBoneMatrices();
 }
 final Districts districts;
 final String[] cast={"Guard","Ranger","Court","Scout","Runner","Elder"};
 final Rig[][] actors=new Rig[6][27];
 final int[][] props=new int[9][24];
 final int[] used=new int[9],shown=new int[9],bodyCount=new int[6],previous=new int[6];
 final Match.Item[] nearby=new Match.Item[22];
 final float[] distances=new float[22];
 final float[] scratch=new float[16];
 float zoom,refresh,clock,arm=1,groundY;
 Match last;
 Stage(Main app){
  this.app=app;districts=new Districts(app,app.bytes("placements"));
 }
 int prop(int kind){
  if(used[kind]>=props[kind].length)return 0;
  int index=used[kind]++;
  if(props[kind][index]==0)props[kind][index]=app.instance("gear"+kind).getRoot();
  return props[kind][index];
 }
 void show(int kind,float x,float y,float z,float yaw,float scale){
  int id=prop(kind);if(id!=0)app.place(id,x,y,z,yaw,scale);
 }
 void draw(Match g,float dt,int style,boolean camp,boolean ready){
  Match.Unit h=g.hero;clock+=dt;
  if(last!=g){last=g;refresh=0;zoom=0;arm=1;groundY=g.b.floor(h.x,h.z);}
  java.util.Arrays.fill(used,0);java.util.Arrays.fill(bodyCount,0);
  java.util.Arrays.fill(displayed,false);
  int detailed=1;
  for(int i=0;i<(camp?1:g.units.length);i++){
   Match.Unit u=g.units[i];float d=u.dist(h.x,h.z);
   if(i>0&&(u.hp<=0||d>103||!visible(g,u.x,u.z,76)))continue;
   float y=g.b.floor(u.x,u.z),yaw=camp?-3:(float)toDegrees(u.yaw);
   if(d<16)show(8,u.x,y+.029f,u.z,yaw,u.riding?2.3f:1);
   if(i==0&&style==0){
    if(app.light()&&light==null)light=new Courier(app,"travel");
    if(!app.light()&&heavy==null)heavy=new Courier(app,"courier");
    Courier chosen=app.light()?light:heavy;
    if(player!=null&&player!=chosen)app.place(player.asset.getRoot(),0,-500,0,0,1);
    player=chosen;
    player.update(u,y+(u.riding?seat[u.mount]-.37f:0),camp,dt);
   }else{
   if(i==0&&player!=null)app.place(player.asset.getRoot(),0,-500,0,0,1);
   int look=(style+i)%3;
   int group=i==0||!app.light()&&d<7&&detailed-- >0?look:look+3;
   int j=bodyCount[group]++;
   Rig rig=actors[group][j];
   if(rig==null)rig=actors[group][j]=new Rig(app.instance(cast[group]),app.engine.getTransformManager());
   float bob=.016f*(float)Math.abs(Math.sin(rig.swing))*rig.stride;
   float root=y+bob+u.jump+(u.riding?seat[u.mount]-.85f:u.low?-.27f:0);
   app.place(rig.body.getRoot(),u.x,root,u.z,yaw,1);
   rig.pose(clock+i,dt,u.speed,u.jump,u.riding,u.low,!u.riding&&u.weapon==3,u.attack,u.riding||d>40?0:prop(u.weapon),look);
   if(u.vest&&d<32)show(5,u.x,root+1.26f,u.z,yaw,1);
   }
   if(u.riding)ride(u.mount,u.x,y,u.z,u.yaw,u.speed);
   if(u.attack>.16&&u.weapon==3){
    float t=1-(u.attack-.16f)*5;
    float x=u.x+t*(u.shotX-u.x),z=u.z+t*(u.shotZ-u.z);
    show(4,x,y+1.35f+t*(g.b.floor(u.shotX,u.shotZ)-y)+1.8f*t*(1-t),z,yaw,.7f);
   }
  }
  if(!camp){
   refresh-=dt;
   if(refresh<=0){
    refresh=.21f;java.util.Arrays.fill(nearby,null);java.util.Arrays.fill(distances,53);
    for(Match.Item it:g.loot)if(it.live){
     float d=h.dist(it.x,it.z);int i=nearby.length-1;
     if(d>=distances[i])continue;
     while(i>0&&distances[i-1]>d){nearby[i]=nearby[i-1];distances[i]=distances[i-1];i--;}
     nearby[i]=it;distances[i]=d;
    }
   }
   for(Match.Item it:nearby)if(it!=null&&it.live){
    boolean cart=it.kind==7;
    if(!visible(g,it.x,it.z,cart?35:23))continue;
    if(!cart&&h.dist(it.x,it.z)<.62f)continue;
    if(cart){
     if(h.dist(it.x,it.z)<38)ride(it.rank,it.x,g.b.floor(it.x,it.z),it.z,1.1f,0);
     continue;
    }
    show(it.kind,it.x,g.b.floor(it.x,it.z)+(it.kind==3?.72f:it.kind<4?.29f:.21f),it.z,
      (it.x+it.z)*13,it.kind<4?1:1.35f);
   }
  }
  for(int k=0;k<3;k++)if(!displayed[k]&&mounts[k]!=null)
   app.place(mounts[k].getRoot(),0,-500,0,0,1);
  for(int i=0;i<6;i++){
   for(int j=bodyCount[i];j<previous[i];j++)app.place(actors[i][j].body.getRoot(),0,-500,0,0,1);
   previous[i]=bodyCount[i];
  }
  for(int i=0;i<9;i++){
   for(int j=used[i];j<shown[i];j++)app.place(props[i][j],0,-500,0,0,1);
   shown[i]=used[i];
  }
  float ground=g.b.floor(h.x,h.z);
  groundY+=(ground-groundY)*(1-(float)exp(-dt*16));
  float y=Math.max(ground-.16f,groundY)+h.jump+(h.low?1.21f:h.riding?seat[h.mount]+.7f:1.4f);
  if(camp){app.camera.lookAt(h.x-.61,y+.13,-h.z-2.89,h.x-.61,y-.48,-h.z,0,1,0);return;}
  zoom+=((g.aim?1:0)-zoom)*min(1,dt*12);
  float dx=Match.sinf(g.yaw),dz=Match.cosf(g.yaw),length=(h.riding?6.8f:3.85f)-zoom*1.9f;
  float back=length*Match.cosf(g.pitch),ox=-dx*back+.46f*dz,oz=-dz*back-.46f*dx,oy=length*Match.sinf(g.pitch),k=.05f;
  for(int n=1;n<=24;n++){
   float t=n/24f,x=h.x+t*ox,z=h.z+t*oz;
   if(g.b.blocked(x,z,.13f)||g.b.floor(x,z)+.16f>y+t*oy)break;
   k=t;
  }
  // Retract immediately, ease out after the obstruction clears.
  arm=k<arm?k:arm+(k-arm)*(1-(float)exp(-7*dt));
  k=arm;
  float x=h.x+k*ox,z=h.z+k*oz;
  app.camera.lookAt(x,y+k*oy,-z,x+dx,y+k*oy-tan(g.pitch),-z-dz,0,1,0);
 }
}

/** Single high-detail actor. Equipment remains parented to the authored hand sockets. */
final class Courier {
 final Main app;
 final FilamentAsset asset;
 final Animator anim;
 final int cord,flight;
 boolean flying;
 final int[] equipment=new int[4];
 final int[] moves=new int[4];
 final int idle,walk,run,jump,crouch,sit;
 int action=-1,old=-1,shown=-2;
 float time,oldTime,fade,phase,heading;
 Match.Unit tracked;
 Courier(Main main,String model){
  app=main;asset=main.load(model);anim=asset.getInstance().getAnimator();
  cord=asset.getFirstEntityByName("Cord");flight=asset.getFirstEntityByName("AshFlight");
  int k=0;
  for(String name:new String[]{"Crescent","Reed","Bell","Arc"}){
   int entity=asset.getFirstEntityByName(name);
   if(entity==0)throw new IllegalStateException(name);
   equipment[k++]=entity;
  }
  k=0;
  for(String n:new String[]{"CrescentArc","ReedReach","BellRise","BowDraw"})moves[k++]=find(n);
  idle=find("Idle");walk=find("Walk");run=find("Run");jump=find("JumpLand");
  crouch=find("Crouch");sit=find("Seated");
 }
 int find(String name){
  for(int i=0;i<anim.getAnimationCount();i++)if(name.equals(anim.getAnimationName(i)))return i;
  throw new IllegalStateException(name);
 }
 void update(Match.Unit u,float floor,boolean camp,float dt){
  int item=u.riding?-1:u.weapon;
  if(shown!=item){
   for(int i=0;i<4;i++){
    app.scene.removeEntity(equipment[i]);
    if(i==item)app.scene.addEntity(equipment[i]);
   }
   app.scene.removeEntity(cord);app.scene.removeEntity(flight);flying=false;
   if(item==3)app.scene.addEntity(cord);
   shown=item;
  }
  float target=u.yaw;
  Match game=app.game;
  if(!camp&&!u.riding&&!game.aim&&u.attack==0&&u.speed>.18f)
   target+=(float)Math.atan2(game.moveX,game.moveZ);
  if(tracked!=u||camp||u.riding){tracked=u;heading=target;}
  else heading+=(float)Math.atan2(Math.sin(target-heading),Math.cos(target-heading))*
    (1-(float)Math.exp(-(u.attack>0?32:14)*dt));
  app.place(asset.getRoot(),u.x,floor+u.jump,u.z,
    180+(camp?-3:(float)Math.toDegrees(heading)),1);
  int next=camp?idle:u.riding?sit:u.jump>.01f?jump:u.low?crouch:u.attack>0?moves[u.weapon]:
   u.speed<.12f?idle:u.speed>3?run:walk;
  if(next!=action){old=action;oldTime=time;action=next;time=fade=0;}
  float len=anim.getAnimationDuration(action);
  if(action==walk||action==run){
   // Limit cadence when arcade travel exceeds the captured stride length.
   float cycles=action==walk?Math.min(1.35f,u.speed/.94f):Math.min(2.15f,1.40f+.087f*u.speed);
   phase=(phase+dt*cycles)%1;
   time=phase*len;
  }else if(action==jump)time=Math.min(time+dt,len);
  else if(action==moves[u.weapon])time=(1-u.attack/.36f)*len;
  else time=(time+dt)%len;
  boolean fired=action==moves[3];
  if(fired!=flying){if(fired)app.scene.addEntity(flight);else app.scene.removeEntity(flight);flying=fired;}
  anim.applyAnimation(action,time);
  fade=Math.min(1,fade+dt*(u.attack>0?14:7));
  if(old>=0&&fade<1)anim.applyCrossFade(old,oldTime,fade);
  anim.updateBoneMatrices();
 }
}
