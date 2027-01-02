package game.dhara;
import android.graphics.*;
import android.view.*;
import android.content.SharedPreferences;
import java.util.Random;
import static java.lang.Math.*;

/** Controls and hit testing share a 540-unit landscape canvas. */
final class Hud extends View {
 static final int CAMP=0,LOAD=1,PLAY=2,PAUSE=3,MAP=4,BAG=5,END=6,SETTINGS=7,EDIT=8;
 static final int INK=0xe2132429,GOLD=0xffedba6c,MINT=0xff63daca,PAPER=0xfff5f0da,RED=0xffed735b;
 static final String[] cast={"Courier","Indigo","Ochre"},ranks={"Common","Rare","Epic","Legendary"};
 static final int[] sizes={5,15,30,79},rates={30,60,90,120};
 final Main app;final SharedPreferences prefs;final Paint p=new Paint(3);
 final Bitmap chart=Bitmap.createBitmap(501,501,Bitmap.Config.ARGB_8888);
 int page,style,cap,volume,count,sensitivity,played,wins,best,record,scale;
 boolean kick,left,stats,portrait,surfaces,batch;int effects;
 int move=-1,look=-1,attack=-1;
 float W,C,mx,my,lx,ly,ratio,tx,ty;
 int fps,quality;
 float swapUntil;
 boolean relaxed,veteran;
 final Match.Item[] choices=new Match.Item[3];
 static final String[] icons={"Strike","Thrust","Gada","Fire","Heal","Vest","Quiver","Ride","Ward","Halo","Fan"};
 static final String[] rides={"Horse","Elephant","Chariot","Skiff"};
 // Touch and draw share these exact bounds in both the mirrored HUD and pack.
 boolean offer(Match.Item it,Match.Unit h,float x,float y,float w,float ht){
  if(canvas==null)return hit(x,y,w,ht);
  int k=it.kind;
  boolean ride=k==7,weapon=Match.equipable(k);
  String title=ride?rides[it.rank]:Match.names[k];
  String verb=ride?(it.rank==3?"Board":it.rank==2?"Drive":"Ride"):k==h.weapon||k==h.other?"Upgrade":weapon&&h.other>=0?"Replace":"Take";
  int qty=k==6?Math.min(12,48-h.arrows):1;
  float cy=y+ht*.5f;
  box(x,y,w,ht,0xf4091922);box(x,y,4,ht,GOLD);
  dot(x+27,cy,18,0xff28404b);
  glyph(ride&&it.rank==3?"Boat":ride&&it.rank==2?"Wheel":ride&&it.rank==1?"Elephant":icons[k],x+27,cy,19,PAPER);
  float mid=x+(w-18)*.5f;
  label(title,mid,cy-9,16,PAPER);
  label(weapon?ranks[it.rank]+" ×1":ride?"Mount":"×"+qty,mid,cy+10,13,MINT);
  box(x+w-63,y+4,59,ht-8,GOLD);
  glyph(ride?"Exit":"Collect",x+w-34,cy-7,15,INK);
  label(verb,x+w-34,cy+10,13,INK);

  return false;
 }
 void slot(int item,float x,boolean selected,int arrows){
  int ink=selected?GOLD:PAPER;
  box(x,481,128,49,0xee0a1a22);
  box(x,481,128,3,selected?GOLD:0x906d939b);
  if(item<0){label("Empty",x+64,505,15,0xffa3b7c0);return;}
  glyph(icons[item],x+21,506,21,ink);
  label(Match.names[item],x+80,497,16,PAPER);
  label((selected?"STOW":x<C?"DRAW":"SWAP")+(item==3?"  "+arrows:""),x+80,517,13,ink);
 }
 Canvas canvas;
 Hud(Main app){
  super(app);this.app=app;setFocusable(true);setClickable(true);
  prefs=app.getSharedPreferences("local",0);
  relaxed=prefs.getBoolean("relaxed",false);
  count=prefs.getInt("count",3);style=prefs.getInt("style",0);volume=prefs.getInt("volume",2);veteran=prefs.getBoolean("veteran",false);scale=prefs.getInt("scale",1);
  cap=prefs.getInt("cap",30);sensitivity=prefs.getInt("sensitivity",3);left=prefs.getBoolean("left",false);
  played=prefs.getInt("played",0);wins=prefs.getInt("wins",0);best=prefs.getInt("best",0);
  kick=prefs.getBoolean("kick",false);
  effects=prefs.getInt("effects",0)&15;batch=prefs.getBoolean("batch",true);quality=prefs.getInt("quality",0);surfaces=prefs.getBoolean("surfaces",false);stats=prefs.getBoolean("stats",false);
  for(int i=0;i<padX.length;i++){
   padX[i]=prefs.getFloat("padX"+i,baseX[i]);padY[i]=prefs.getFloat("padY"+i,baseY[i]);
  }
  if(!supports(cap))cap=30;
  int[] colors=new int[501*501];byte[] map=app.basin.map;
  for(int i=0;i<colors.length;i++){
   int j=4+7*i;float x=i%501*4-1000,z=i/501*4-1000;
   colors[(500-i/501)*501+i%501]=(map[j+6]&255)<106?0xff154155:app.basin.wet(x,z)?0xff3991aa:Color.rgb(map[j+2]&255,map[j+3]&255,map[j+4]&255);
  }
  chart.setPixels(colors,0,501,0,0,501,501);
 }
 boolean supports(int rate){
  float hz=app.getWindowManager().getDefaultDisplay().getRefreshRate();
  return rate==30||abs(hz-rate*round(hz/rate))<1&&hz>=rate-.5f;
 }
 void save(){invalidate();
  SharedPreferences.Editor layout=prefs.edit();
  for(int i=0;i<padX.length;i++)layout.putFloat("padX"+i,padX[i]).putFloat("padY"+i,padY[i]);
  layout.apply();
  prefs.edit().putBoolean("kick",kick).putInt("effects",effects).putBoolean("batch",batch).putBoolean("relaxed",relaxed).putBoolean("surfaces",surfaces).putInt("quality",quality).putInt("style",style).putInt("volume",volume).putBoolean("veteran",veteran).putInt("count",count).putInt("cap",cap)
    .putInt("scale",scale).putBoolean("stats",stats).putInt("sensitivity",sensitivity).putBoolean("left",left)
    .putInt("played",played).putInt("wins",wins).putInt("best",best).apply();
 }
 void clear(){
  drag=owner=-1;move=look=attack=-1;app.game.fire=false;app.game.moveX=app.game.moveZ=0;
 }
 void enter(int n){clear();page=n;invalidate();android.util.Log.i("Dhara","PAGE "+n);}
 void pause(){if(page==PLAY||page==MAP||page==BAG)enter(PAUSE);else clear();}
 void back(){
  if(page==CAMP)app.finish();
  else if(page==EDIT){save();enter(SETTINGS);}
  else if(page==PLAY)pause();
  else if(page==MAP||page==BAG||page==PAUSE)enter(PLAY);
  else if(page!=LOAD)camp();
 }
 void camp(){app.game=new Match(app.basin,3,0,5);enter(CAMP);}
 int roundNumber;
 void start(){
  swapUntil=0;save();app.game=new Match(app.basin,app.profile?71:new Random().nextInt(),app.profile&&app.getIntent().getBooleanExtra("orchard",false)?2:0,sizes[count]);enter(LOAD);
  Match match=app.game;match.relaxed=relaxed;match.veteran=veteran;
  if(app.profile&&app.getIntent().getBooleanExtra("finishScene",false)){
   match.time=324.8f;match.hero.hp=5;
  }
  match.hero.weapon=app.previewItem();
  match.comparison=app.profile&&app.getIntent().getBooleanExtra("pairedRoute",false);
  if(!app.profile||app.getIntent().getBooleanExtra("flight",false))match.board();
  if(app.profile&&(app.probe==12||app.probe==13)){
   match.hero.x=-136;match.hero.z=24;match.yaw=0;match.pitch=.13f;
  }
  if(app.profile&&(app.probe==16||app.probe==17)){
   match.hero.x=-97;match.hero.z=-92;match.yaw=1.57f;match.pitch=.27f;
  }
  // Test-only sightlines through existing open terrain. No prop injection.
  if(app.profile&&app.getIntent().hasExtra("grove")){
   int family=app.getIntent().getIntExtra("grove",10);
   java.nio.ByteBuffer data=java.nio.ByteBuffer.wrap(app.bytes("placements")).order(java.nio.ByteOrder.LITTLE_ENDIAN);
   while(data.hasRemaining()){
    int kind=data.get()&255;float x=data.getFloat(),y=data.getFloat(),z=data.getFloat();
    data.getFloat();float size=data.getFloat();
    if(kind!=family||size<1.35f||size>1.9f||y<3||Math.abs(x)>660||Math.abs(z)>660)continue;
    boolean clear=true;
    for(int i=1;i<=15;i++)
     if(match.b.blocked(x,z-i,.48f)||Math.abs(match.b.floor(x,z-i)-y)>1.1f)clear=false;
    if(!clear)continue;
    match.hero.x=x;match.hero.z=z-11;match.yaw=0;match.pitch=-.185f;
    android.util.Log.i("Dhara","GROVE_VIEW "+family);break;
   }
  }
  if(app.profile&&app.getIntent().getBooleanExtra("target",false)){
   if(app.getIntent().getBooleanExtra("mantle",false)){
    match.hero.vest=true;match.units[1].vest=true;kick=app.getIntent().getBooleanExtra("rollTest",true);
    android.util.Log.i("Dhara","MANTLE_PREVIEW");
   }
   Match.Unit target=match.units[1];
   target.x=target.tx=match.hero.x;target.z=target.tz=match.hero.z+1.9f;
   target.think=90;match.yaw=0;
  }
  if(app.profile&&app.getIntent().hasExtra("mount")){
   int ride=app.getIntent().getIntExtra("mount",0);
   for(Match.Item p:match.loot)if(p.kind==7&&p.rank==ride&&(!app.getIntent().getBooleanExtra("pasture",false)||p.x>100&&p.z>100)){
    match.hero.x=p.x;match.hero.z=p.z;match.take(match.hero,p);break;
   }
   android.util.Log.i("Dhara","RIDING "+match.hero.riding+" "+match.hero.mount);
  }
  if(app.profile&&app.getIntent().getBooleanExtra("merchant",false)){
   for(Basin.Feature f:match.b.galleries)if(Math.abs(f.x+384.84f)<.2f&&Math.abs(f.z+216.79f)<.2f){
    match.hero.x=f.X(-3.8f,-1.6f);match.hero.z=f.Z(-3.8f,-1.6f);
    match.yaw=(float)Math.atan2(-f.s-.63f*f.c,f.c-.63f*f.s);
    android.util.Log.i("Dhara","MERCHANT_ROOM");
   }
  }
  if(app.profile&&app.getIntent().getBooleanExtra("gallery",false)){
   Basin.Feature f=match.b.galleries.get(0);
   match.hero.x=f.X(-2.2f,-2.65f);match.hero.z=f.Z(-2.2f,-2.65f);
   match.yaw=(float)Math.atan2(-f.s,f.c);
  }
  android.util.Log.i("Dhara","MATCH_LOAD round="+(++roundNumber)+" alive="+match.alive+" time="+match.time+" hp="+match.hero.hp+" item="+match.hero.weapon+" kills="+match.hero.kills);
 }
 void result(){record=app.game.hero.kills;played++;if(app.game.won())wins++;best=max(best,record);save();enter(END);}
 void box(float x,float y,float w,float h,int color){p.setColor(color);canvas.drawRoundRect(x,y,x+w,y+h,5,5,p);}
 void dot(float x,float y,float r,int col){p.setColor(col);canvas.drawCircle(x,y,r,p);}
 void line(float x,float y,float u,float v,float width,int color){p.setColor(color);p.setStrokeWidth(width);canvas.drawLine(x,y,u,v,p);}
 void label(String s,float x,float y,float size,int color){
  p.setTextAlign(Paint.Align.CENTER);p.setTextSize(size);p.setColor(color);p.setFakeBoldText(size>16);
  canvas.drawText(s,x,y+size*.35f,p);
 }
 boolean hit(float x,float y,float w,float h){return tx>=x&&ty>=y&&tx<x+w&&ty<y+h;}
 boolean button(String s,float x,float y,float w,float h,boolean selected){
  if(canvas==null)return hit(x,y,w,h);
  if(s.equals("JUMP")||s.equals("Riding  /  Exit")){
   boolean air=s.equals("JUMP");
   box(x,y,w,h,air?GOLD:INK);
   glyph(air?"Canopy":"Exit",x+36,y+h/2,air?30:21,air?INK:PAPER);
   label(air?"JUMP":"Dismount",x+w*.60f,y+h/2,17,air?INK:PAPER);return false;
  }
  if(page==PLAY&&(s.equals("Pause")||s.equals("Pack"))){
   dot(x+w/2,y+h/2,23,0x940b1820);glyph(s,x+w/2,y+h/2,19,PAPER);return false;
  }
  box(x,y,w,h,selected?GOLD:INK);label(s,x+w/2,y+h/2,w<100?14:17,selected?INK:PAPER);return false;
 }
 boolean row(String s,int n,boolean main){return button(s,C-146,126+n*59,292,50,main);}
 final Path mark=new Path();
 void glyph(String s,float x,float y,float size,int color){
  canvas.save();canvas.translate(x,y);canvas.scale(size/24,size/24);
  p.setStrokeCap(Paint.Cap.ROUND);p.setStrokeJoin(Paint.Join.ROUND);p.setColor(color);
  p.setStrokeWidth(2.7f);p.setStyle(Paint.Style.STROKE);
  if(s.equals("Jump")){
   line(-15,14,13,14,2,color);
   line(-13,6,-13,-10,2.7f,color);line(-18,-5,-13,-10,2.7f,color);line(-13,-10,-8,-5,2.7f,color);
   p.setStyle(Paint.Style.FILL);dot(4,-13,3.6f,color);
   line(2,-7,0,1,5.8f,color);line(2,-6,11,-9,3,color);line(11,-9,15,-16,3,color);
   line(0,-6,-6,0,3,color);line(0,1,10,-1,4,color);line(10,-1,14,5,3.6f,color);
   line(0,1,-2,7,4,color);line(-2,7,-8,8,3.6f,color);
  }else if(s.equals("Canopy")){
   canvas.drawArc(-16,-14,16,13,180,180,false,p);
   line(-16,0,16,0,2,color);line(-16,0,0,14,2,color);line(16,0,0,14,2,color);
   line(0,0,0,14,2,color);canvas.drawArc(-6,-14,6,13,180,180,false,p);
  }else if(s.equals("Collect")){
   line(-14,6,-14,13,3,color);line(-14,13,14,13,3,color);line(14,13,14,6,3,color);
   line(0,5,0,-14,3,color);line(0,-14,-7,-7,3,color);line(0,-14,7,-7,3,color);
  }else if(s.equals("Vest")||s.equals("Ward")){
   mark.rewind();mark.moveTo(0,15);
   if(s.equals("Ward")){
    mark.quadTo(-14,7,-13,-10);mark.lineTo(0,-15);mark.lineTo(13,-10);mark.quadTo(14,7,0,15);
   }else{
    mark.lineTo(-12,15);mark.lineTo(-12,-2);mark.lineTo(-9,-14);mark.lineTo(-5,-14);
    mark.quadTo(0,-4,5,-14);mark.lineTo(9,-14);mark.lineTo(12,-2);mark.lineTo(12,15);
   }
   mark.close();canvas.drawPath(mark,p);line(0,-6,0,10,2,color);
  }else if(s.equals("Quiver")){
   canvas.rotate(26);
   for(int i=-8;i<=8;i+=8){line(i,-14,i,14,2.6f,color);line(i,-14,i-3,-8,2,color);line(i,-14,i+3,-8,2,color);}
  }else if(s.equals("Elephant")){
   canvas.drawOval(-15,-11,-4,5,p);canvas.drawOval(4,-11,15,5,p);
   canvas.drawArc(-8,-14,8,3,180,180,false,p);
   mark.rewind();mark.moveTo(-4,2);mark.lineTo(-4,10);mark.quadTo(0,18,7,11);
   mark.lineTo(4,9);mark.lineTo(4,2);canvas.drawPath(mark,p);
  }else if(s.equals("Ride")){
   mark.rewind();mark.moveTo(-10,14);mark.lineTo(-3,0);mark.lineTo(-10,4);mark.lineTo(-15,0);
   mark.lineTo(-5,-10);mark.lineTo(-5,-16);mark.quadTo(13,-12,12,14);mark.close();
   canvas.drawPath(mark,p);dot(-3,-6,1,color);
  }else if(s.equals("Boat")){
   line(-16,0,16,0,3,color);line(-16,0,-9,9,3,color);line(16,0,9,9,3,color);line(-9,9,9,9,3,color);line(-5,0,8,-13,3,color);
  }else if(s.equals("Wheel")){
   dot(0,0,14,color);for(int j=0;j<3;j++){line(0,-14,0,14,2,color);canvas.rotate(60);}
  }else if(s.equals("Pause")){
   line(-5,-9,-5,9,5,color);line(5,-9,5,9,5,color);
  }else if(s.equals("Pack")){
   canvas.drawRoundRect(-12,-11,12,14,5,5,p);canvas.drawRoundRect(-8,1,8,11,2,2,p);
   canvas.drawArc(-6,-16,6,-5,180,180,false,p);
  }else if(s.equals("Aim")){
   dot(0,0,11,color);dot(0,0,1,color);
   for(int i=0;i<4;i++){line(0,8,0,16,2.5f,color);canvas.rotate(90);}
  }else if(s.startsWith("Heal")){
   box(-12,-12,24,24,0xc03a8277);
   line(0,-8,0,8,4,color);line(-8,0,8,0,4,color);
  }else if(s.equals("Cast")||s.equals("Thrust")){
   if(s.equals("Cast")){
    canvas.drawArc(-19,-15,34,32,202,98,false,p);
    line(-15,11,-6,11,2,color);line(-12,6,-6,6,2,color);
   }
   canvas.rotate(s.equals("Cast")?63:26);
   line(0,-17,0,16,3,color);line(0,-17,-4,-8,3,color);line(0,-17,4,-8,3,color);
   line(-4,-8,4,-8,2,color);
  }else if(s.equals("Gada")){
   canvas.rotate(40);dot(0,-8,8,color);line(0,0,0,16,4,color);
   line(-4,14,4,14,3,color);line(0,-15,0,-1,2,color);
  }else if(s.equals("Halo")){
   canvas.drawCircle(0,0,14,p);canvas.drawCircle(0,0,8,p);line(-10,10,-5,5,3,color);
  }else if(s.equals("Fan")){
   canvas.rotate(38);line(-4,-17,-4,17,4,color);
   canvas.drawArc(-18,-18,13,6,-58,116,false,p);line(-4,-15,6,-16,3,color);line(-4,0,6,4,3,color);
  }else if(s.equals("Strike")){
   canvas.rotate(43);mark.rewind();mark.moveTo(0,-18);mark.lineTo(-3.4f,-10);mark.lineTo(-2,7);mark.lineTo(2,7);mark.lineTo(3.4f,-10);mark.close();
   p.setStyle(Paint.Style.FILL);canvas.drawPath(mark,p);line(-8,7,8,7,3,color);line(0,7,0,15,3,color);dot(0,16,2,color);
  }else if(s.equals("Fire")){
   canvas.rotate(43);canvas.drawArc(-16,-10,16,24,200,140,false,p);
   mark.rewind();mark.moveTo(-15,1);mark.lineTo(0,13);mark.lineTo(15,1);canvas.drawPath(mark,p);
   line(0,13,0,-16,2,color);line(0,-16,-4,-11,2,color);line(0,-16,4,-11,2,color);
  }else if(s.equals("Pulse")){
   canvas.drawCircle(0,0,8,p);canvas.drawCircle(0,0,16,p);
   for(int i=0;i<8;i++){line(0,18,0,22,2,color);canvas.rotate(45);}
  }else if(s.equals("Exit")){
   line(-7,-10,-7,10,3,color);line(-7,0,14,0,3,color);line(14,0,8,-6,3,color);line(14,0,8,6,3,color);
  }else{
   boolean low=s.equals("Low");
   if(low)canvas.translate(0,5);
   p.setStyle(Paint.Style.FILL);dot(5,-13,3.8f,color);
   line(1,-7,-5,low?0:3,6,color);line(-5,low?0:3,6,low?0:6,4,color);
   line(6,low?0:6,4,low?10:15,3.5f,color);
   line(-5,low?0:3,low?-12:-8,low?8:11,4,color);
   line(low?-12:-8,low?8:11,low?-4:-16,low?8:7,3,color);
   line(1,-7,7,-1,3,color);line(7,-1,14,-6,3,color);
   line(-1,-7,-9,-7,3,color);line(-9,-7,-14,-1,3,color);
   if(low)line(-15,11,14,11,2,color);
   if(s.equals("Sprint")){line(-20,-7,-14,-7,2,color);line(-19,-2,-17,-2,2,color);}
  }
  p.setStyle(Paint.Style.FILL);p.setStrokeCap(Paint.Cap.BUTT);canvas.restore();
 }
 static final String[] padIcons={"Strike","Cast","Aim","Jump","Low","Heal","Sprint"};
 static final float[] baseX={78,179,79,179,162,72,90},baseY={352,245,246,355,455,455,246},radii={46,34,32,32,32,32,34};
 final float[] padX=baseX.clone(),padY=baseY.clone();
 int drag=-1,owner=-1;
 float grabX,grabY;
 float pad(int i){return radii[i]*(.88f+.12f*scale);}
 float px(int i){return left!=(i==6)?padX[i]:W-padX[i];}
 void resetPads(){System.arraycopy(baseX,0,padX,0,7);System.arraycopy(baseY,0,padY,0,7);}
 void position(float x,float y){
  int i=drag;
  // Reserve space for the pickup prompt, inventory, joystick and map.
  float radius=radii[i]*1.12f;
  float u=max(radius+6,min(min(302,C-38)-radius,(left!=(i==6)?x:W-x)));
  float v=max((i==6?164:194)+radius,min((i==6?303:532)-radius,y));
  if(v+radius>469)u=min(u,C-144-radius);
  for(int j=0;j<6&&i!=6;j++)
   if(i!=j&&hypot(padX[j]-u,padY[j]-v)<(radii[i]+radii[j])*1.12f+6)return;
  padX[i]=u;padY[i]=v;
 }
 boolean control(String s,int i,boolean active){
  float x=px(i),y=padY[i],r=pad(i);
  if(canvas==null)return hypot(tx-x,ty-y)<r+3;
  boolean primary=r>39;
  dot(x,y,r,active?0xe8ae7327:0xab091620);
  p.setStyle(Paint.Style.STROKE);p.setStrokeWidth(primary?2.3f:1.35f);
  dot(x,y,r-1,active||primary?GOLD:0x90ffffff);
  if(primary){p.setStrokeWidth(1);dot(x,y,r-6,0x50fff6d1);}
  p.setStyle(Paint.Style.FILL);
  glyph(s,x,y,r*.78f,PAPER);
  if(s.startsWith("Heal")){dot(x+19,y+19,10,INK);label(Integer.toString(app.game.hero.meds),x+19,y+19,13,MINT);}
  return false;
 }
 void map(float x,float y,float side,boolean full){
  Match g=app.game;Match.Unit h=g.hero;
  float unit=side/(full?2000:320),u=x+side/2,v=y+side/2;
  if(!full){u-=h.x*unit;v+=h.z*unit;}
  box(x-2,y-2,side+4,side+4,INK);
  canvas.save();canvas.clipRect(x,y,x+side,y+side);
  canvas.drawBitmap(chart,null,new RectF(u-1000*unit,v-1000*unit,u+1000*unit,v+1000*unit),p);
  if(!full){
   for(Match.Item it:g.loot)if(it.live&&it.kind==7&&h.dist(it.x,it.z)<220)
    dot(u+it.x*unit,v-it.z*unit,3,GOLD);
   label("N",x+side/2,y+10,12,PAPER);
  }
  float cx=u+g.cx*unit,cz=v-g.cz*unit;
  p.setStyle(Paint.Style.STROKE);p.setStrokeWidth(2);dot(cx,cz,g.radius*unit,MINT);p.setStyle(Paint.Style.FILL);dot(cx,cz,3,MINT);
  for(int[] b:Basin.bridges)line(u+(b[0]-57)*unit,v-b[1]*unit,u+(b[0]+57)*unit,v-b[1]*unit,3,GOLD);
  if(full){
   for(Match.Item it:g.loot)if(it.live)dot(u+it.x*unit,v-it.z*unit,it.kind==7?3:1.35f,it.kind==7?GOLD:PAPER);
   for(int i=0;i<9;i++){
    float[] location=Basin.sites[i];float a=u+location[0]*unit,b=v-location[1]*unit;
    box(a-33,b-8,66,16,INK);label(Basin.names[i],a,b,11,PAPER);
   }
  }
  if(g.flight!=0){
   float dx=g.span*Match.sinf(g.routeYaw),dz=g.span*Match.cosf(g.routeYaw);
   line(u+(g.pathX-dx)*unit,v-(g.pathZ-dz)*unit,u+(g.pathX+dx)*unit,v-(g.pathZ+dz)*unit,3,GOLD);
   dot(u+g.pathX*unit,v-g.pathZ*unit,5,MINT);
  }
  float hx=u+h.x*unit,hz=v-h.z*unit;
  if(g.marked){float a=u+g.markX*unit,b=v-g.markZ*unit;line(hx,hz,a,b,2,GOLD);dot(a,b,5,GOLD);}
  dot(hx,hz,6,INK);dot(hx,hz,3,PAPER);
  line(hx,hz,hx+Match.sinf(g.yaw)*12,hz-Match.cosf(g.yaw)*12,3,PAPER);
  if(!full&&g.ping>0){
   float dx=(g.pingX-h.x)*unit,dz=(h.z-g.pingZ)*unit;
   float radius=max(.01f,Match.length(dx,dz));
   float scale=max(12,radius)/radius;
   float px=hx+dx*scale,py=hz+dz*scale;
   int tint=g.eliminated?GOLD:RED;
   dot(px,py,6,INK);dot(px,py,4,tint);
   p.setStyle(Paint.Style.STROKE);p.setStrokeWidth(2);
   dot(px,py,7+5*(1-g.ping/1.3f),tint);p.setStyle(Paint.Style.FILL);
   label(g.eliminated?"OUT":"HIT",x+side-22,y+side-12,13,tint);
  }
  canvas.restore();
 }
 void layout(int finger){
  Match g=app.game;Match.Unit h=g.hero;
  boolean draw=canvas!=null;
  if(page==EDIT){
   if(draw){
    canvas.drawColor(INK);label("Drag controls",C,55,24,PAPER);
    label("The joystick follows your thumb",C,90,16,MINT);
    label("Button size   "+(scale+1),C,185,16,GOLD);
   }
   if(button("Reset",C-148,110,140,48,false)){resetPads();invalidate();return;}
   if(button("Done",C+8,110,140,48,true)){save();enter(SETTINGS);return;}
   for(int i=0;i<7;i++)if(control(padIcons[i],i,drag==i)&&owner<0){
    drag=i;owner=finger;grabX=px(i)-tx;grabY=padY[i]-ty;return;
   }
   return;
  }
  if(page==CAMP){
   float x=W-346;
   if(button(relaxed?"1   /   Gentle":veteran?"3   /   Veteran":"2   /   Standard",24,350,176,48,false)){
    boolean next=relaxed;relaxed=!relaxed&&!veteran;veteran=next;save();invalidate();android.util.Log.i("Dhara","VETERAN "+veteran);android.util.Log.i("Dhara","GENTLE "+relaxed);return;
   }
   if(button("Last report",24,408,176,46,false)){Trial.reopen(app);return;}
   if(button("Benchmark",24,464,176,50,false)){new Trial(app).start();return;}
   if(!draw&&tx<x-30){portrait=!portrait;invalidate();return;}
   if(draw){
    box(x-22,25,342,490,0xe8112429);
    label("RANBHOOMI",x+149,82,37,GOLD);label("DHARA VALLEY    /    SURVIVAL",x+149,121,14,PAPER);
    label("Lv "+(1+(played+2*wins)/3)+"   Wins "+wins+"   Played "+played+"   Best "+best,x+149,480,14,MINT);
   }
   if(button("Palette    /    "+cast[style],x,158,298,46,false)){style=(style+1)%3;save();invalidate();}
   if(button("Game sounds    /    "+(volume==0?"Off":volume==1?"Soft":volume==2?"Normal":"Full"),x,212,298,46,false)){volume=(volume+1)%4;save();invalidate();app.foley.play(0,.6f);return;}
   if(button((sizes[count]+1)+" participants",x,266,298,46,false)){count=(count+1)%sizes.length;save();invalidate();}
   if(button("Controls & display",x,320,298,46,false))enter(SETTINGS);
   if(button("ENTER VALLEY",x,388,298,62,true))start();
   return;
  }
  if(page==LOAD){if(draw){canvas.drawColor(INK);label("Entering Dhara Valley",C,267,24,GOLD);}return;}
  if(page==MAP){
   if(draw){canvas.drawColor(INK);map(C-228,25,456,true);label(g.flight!=0&&!g.approach?"Water pins move to shore    /    Steer to cancel guidance":"Tap to mark     /     Gold rides    ·    White caches    ·    Green refuge",C,506,15,PAPER);}
   else if(hit(C-228,25,456,456)){
    float x=(tx-C)*2000/456,z=(253-ty)*2000/456;
    if(g.flight!=0&&!g.approach){
     g.mark(x,z);
     if(app.profile&&g.guided)android.util.Log.i("Dhara","GLIDE_PIN shore="+g.shorePin);
    }else if(g.b.sample(x,z,true)>6){g.marked=true;g.markX=x;g.markZ=z;}enter(PLAY);
   }
   if(button("Close",W-112,24,96,50,false))enter(PLAY);
   return;
  }
  if(page!=PLAY){
   if(draw){
    canvas.drawColor(0xac08161d);
    label(page==END?(g.won()?"LAST STANDING":"DEFEATED"):page==PAUSE?"PAUSED":page==SETTINGS?"SETTINGS":"PACK",C,68,30,GOLD);
   }
   if(page==SETTINGS){
    if(button("Impact roll "+(kick?"On":"Off"),C+160,188,162,46,false))kick=!kick;
    if(button("Move controls",C+160,125,162,46,false)){enter(EDIT);return;}
    if(button("Batch "+(batch?"On":"Off"),C-324,125,162,46,false))batch=!batch;
    if(quality==2&&surfaces){
     if(button("Mirror "+((effects&1)!=0?"On":"Off"),C-324,188,162,46,false))effects^=1;
     if(button("Bloom "+((effects&2)!=0?"On":"Off"),C-324,251,162,46,false))effects^=2;
     if(button("Mist "+((effects&4)!=0?"On":"Off"),C-324,314,162,46,false))effects^=4;
     if(button("Grade "+((effects&8)!=0?"On":"Off"),C-324,377,162,46,false))effects^=8;
    }
    if(row("Look sensitivity    "+sensitivity,0,false))sensitivity=sensitivity%5+1;
    if(row(left?"Left hand attack":"Right hand attack",1,false))left=!left;
    if(row("Button size    "+(scale+1),2,false))scale=(scale+1)%3;
    if(row("Frame cap    "+cap,3,false)){
     for(int i=1;i<=4;i++){int v=rates[((cap/30)-1+i)%4];if(supports(v)){cap=v;break;}}
    }
    if(row("Render meter    "+(stats?"On":"Off"),4,false))stats=!stats;
    if(button("Render   "+(quality==0?"Low":quality==1?"Medium":surfaces?"High + surfaces":"High"),C-146,421,292,45,false)){
     if(quality==2&&!surfaces)surfaces=true;else{quality=(quality+1)%3;surfaces=false;}app.configure();
    }
    if(button("Save",C-146,473,292,46,true)){save();enter(CAMP);}
   }else if(page==PAUSE){
    if(row("Continue",0,true))enter(PLAY);
    if(row("Restart",1,false))start();
    if(row("Return to camp",2,false))camp();
   }else if(page==END){
    if(draw){
     label("Place  "+(g.won()?1:g.alive+1)+" / "+g.units.length+"     ·     "+(g.won()?"Valley secured":g.lostToCircle?"Outside the refuge":"Rival encounter"),C,120,21,PAPER);
     label(record+" eliminations      "+g.pickups+" pickups      "+(int)g.time+" s survived",C,162,17,MINT);
     label("Dhara Valley"+(g.relaxed?"    /    Gentle":g.veteran?"    /    Veteran":"    /    Standard"),C,201,16,GOLD);
    }
    if(row("Play again",2,true))start();
    if(row("Return to camp",3,false))camp();
   }else{
    if(draw){
     label(ranks[h.rank]+"  "+Match.names[h.weapon],C,141,22,PAPER);
     label("Arrows "+h.arrows+"    Remedies "+h.meds+"    Armour "+(h.vest?"ON":"OFF")+"   Ward "+(int)ceil(h.shield),C,183,16,MINT);
    }
    if(button(h.other>=0?"Swap   /   "+ranks[h.other]+" "+Match.names[h.other]:"Reserve empty",C-234,210,284,46,false)){
     if(h.other>=0){h.swap();swapUntil=g.time+.8f;enter(PLAY);}return;
    }
    if(button(h.heal>0?"Healing":h.hp>=100?"Health full":h.meds==0?"No remedies":"Use remedy",C+58,210,176,46,false)){
     h.remedy();if(h.heal>0)enter(PLAY);return;
    }
    int n=g.nearby(choices);
    if(draw)label(n==0?"No usable items within reach":"NEARBY    /    "+n,C,283,15,GOLD);
    for(int j=0;j<n;j++){
     Match.Item item=choices[j];
     if(offer(item,h,C-212,305+j*48,424,44)){
      g.take(h,item);if(!item.live){swapUntil=g.time+.8f;android.util.Log.i("Dhara","PACK_PICKUP "+item.kind);}
      invalidate();return;
     }
    }
    if(button("Close",C-110,462,220,48,true))enter(PLAY);
   }
   return;
  }
  if(!draw&&hit(10,10,129,129)){enter(MAP);return;}
  if(button("Pause",W-93,14,78,46,false)){pause();return;}
  if(g.flight!=0){
   if(draw){
    map(12,12,124,false);
    // Reserve the central descent corridor for the canopy and pilot.
    boolean ferry=g.flight==1;
    int accent=g.approach?GOLD:MINT;
    box(12,144,192,66,INK);
    float cx=35,cy=166;
    if(ferry){
     line(cx-13,cy+4,cx,cy-9,3,GOLD);line(cx,cy-9,cx+13,cy+4,3,GOLD);
     line(cx,cy-8,cx,cy+10,3,PAPER);
    }else{
     for(int k=-3;k<3;k++)line(cx+4*k,cy-8+k*k,cx+4*k+4,cy-8+(k+1)*(k+1),2,accent);
     for(int k=-1;k<=1;k++)line(cx+12*k,cy+1,cx,cy+10,1.5f,PAPER);
     dot(cx,cy+10,2.5f,accent);
    }
    label(ferry?"PUSHPAK":(g.approach?"FINAL":"GLIDE")+"  "+(int)Math.ceil(g.alt)+" m",123,165,15,PAPER);
    String hint=g.approach?"Landing assist":g.guided?(g.shorePin?"Shore ":"Pin ")+(int)h.dist(g.markX,g.markZ)+" m · steer to exit":ferry?"Free jump · "+(int)Math.ceil(Match.TRIP-g.airTime)+" s":"Steer to land";
    label(hint,108,191,12,accent);
    float fraction=ferry?g.airTime/Match.TRIP:g.alt/34f;
    box(18,202,180,3,0xff415356);box(18,202,180*min(1f,max(0f,fraction)),3,accent);
   }
   if(g.flight==1&&button("JUMP",left?35:W-203,347,168,72,true)){
    g.exitFerry();android.util.Log.i("Dhara","CANOPY");return;
   }
   if(!draw){
    if((left?W-tx:tx)<W*.38f&&ty>263&&move<0){move=finger;mx=tx;my=ty;}
    else if(look<0){look=finger;lx=tx;ly=ty;}
   }else if(g.flight==2){
    float xx=move<0?(left?W-117:117):mx,yy=move<0?397:my;
    dot(xx,yy,57,INK);dot(xx+g.moveX*45,yy-g.moveZ*45,20,PAPER);
   }
   return;
  }
  if(button("Pack",W-177,14,78,46,false)){enter(BAG);return;}
  if(h.riding){
   if(button("Riding  /  Exit",C-99,481,198,49,false)){g.dismount();g.interpolate=false;return;}
  }else if(draw){
   slot(h.weapon,C-131,!h.bare,h.arrows);slot(h.other,C+3,false,h.arrows);
   if(g.time<swapUntil){
    box(C-81,386,162,31,INK);label(h.bare?"Free hands":Match.names[h.weapon]+" ready",C,401,16,GOLD);
   }
  }else if(hit(C-131,481,128,49)){
   h.holster();if(app.profile)android.util.Log.i("Dhara","HOLSTER "+h.bare);g.fire=false;swapUntil=g.time+.8f;invalidate();return;
  }else if(hit(C+3,481,128,49)){
   if(h.other>=0){
    h.swap();swapUntil=g.time+.8f;
    performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY);
    android.util.Log.i("Dhara","SLOT_ACTIVE "+h.weapon);
   }
   return;
  }
  if(!h.riding&&!h.bare&&h.weapon!=1){
   String style=h.weapon==9?"Orbit":h.weapon==10?"Eclipse":h.weapon==3?"Echo":h.weapon==2?"Orbit":"Flourish";
   if(control(icons[h.weapon],1,h.alternate&&h.attack>0)){
    if(attack<0)g.perform(h,false,true);if(app.profile)android.util.Log.i("Dhara","SECONDARY "+h.weapon+" "+h.alternate);
    return;
   }
   if(draw)label(style,px(1),padY[1]+pad(1)+9,13,PAPER);
  }
  if(h.weapon==1&&!h.riding&&!h.bare){
   if(control("Cast",1,h.toss&&h.attack>0)){
    if(attack<0){g.attack(h,true);android.util.Log.i("Dhara","CAST "+h.toss+" "+h.attack);}return;
   }
   if(draw)label("Throw",px(1),padY[1]+pad(1)+9,13,PAPER);
  }
  if(control(h.riding?(h.mount==2?"Pulse":"Exit"):h.bare?"Strike":icons[h.weapon],0,attack>=0)){
   if(h.riding&&h.mount==2){
    boolean ok=g.resonate();if(ok)app.chime();
    if(app.profile)android.util.Log.i("Dhara","RESONANCE "+ok+" hits="+g.pulseHits);
   }else if(h.riding)g.dismount();else if(attack<0){attack=finger;g.fire=true;g.attack(h);if(app.profile)android.util.Log.i("Dhara","PRIMARY "+h.weapon+" "+h.attack);}return;
  }
  if(control("Aim",2,g.aim)){g.aim=!g.aim;if(app.profile)android.util.Log.i("Dhara","AIM_VIEW "+g.aim);return;}
  if(control("Jump",3,false)){h.leap();if(app.profile)android.util.Log.i("Dhara","JUMP_V "+h.vy);return;}
  if(control("Low",4,h.low)){if(!h.riding){h.low=!h.low;g.sprint=false;if(app.profile)android.util.Log.i("Dhara","LOW_POSE "+h.low);}return;}
  if(control("Heal "+h.meds,5,h.heal>0)){h.remedy();return;}
  if(control("Sprint",6,g.sprint)){g.sprint=!g.sprint;h.low=false;return;}
  Match.Item near=h.riding?null:g.nearest(h,2.78f);
  if(near!=null){
   float bx=left?18:W-238;
   if(offer(near,h,bx,136,220,54)){
    g.take(h,near);g.interpolate=false;if(!near.live&&Match.equipable(near.kind))swapUntil=g.time+.8f;
    android.util.Log.i("Dhara","EQUIPPED "+h.weapon);return;
   }

  }
  if(!draw){
   if((left?W-tx:tx)<W*.38f&&ty>263&&move<0){move=finger;mx=tx;my=ty;}
   else if(look<0){look=finger;lx=tx;ly=ty;}
   return;
  }
  map(12,12,124,false);
  boolean danger=h.dist(g.cx,g.cz)>g.radius;
  float px=g.marked&&!danger?g.markX:g.cx,pz=g.marked&&!danger?g.markZ:g.cz;
  float angle=(float)atan2(px-h.x,pz-h.z)-g.yaw;
  // Stable right-hand dock leaves the upper silhouette clear through swaps.
  // At narrower aspect ratios use a compact header beside the two menu keys.
  canvas.save();
  float compact=W>=900?.76f:.73f;
  canvas.translate(W-189-144*compact-C*compact,0);
  canvas.scale(compact,.83f);
  box(C-144,12,288,62,0xbb0a161f);
  box(C-144,12,3,62,danger?RED:MINT);
  label(g.alive+" ALIVE",C-88,30,17,PAPER);
  label(h.kills+" OUT",C+6,30,17,GOLD);
  label((int)g.time/60+":"+((int)g.time%60<10?"0":"")+(int)g.time%60,C+94,30,17,PAPER);
  line(C-40,22,C-40,39,1,0x66ffffff);line(C+50,22,C+50,39,1,0x66ffffff);
  if(!danger&&(!g.marked||h.dist(px,pz)<3))label((g.marked?"Marker reached":"Inside refuge")+"   /   Radius "+(int)g.radius+"m",C,57,14,MINT);
  else label((danger?"OUTSIDE":g.marked?"Marker":"Refuge")+"   "+(cos(angle)>.94?"Ahead":sin(angle)>0?"Right":"Left")+" "+(int)h.dist(px,pz)+"m   R "+(int)g.radius,C,57,14,danger?RED:MINT);

  int leftTime=(int)ceil(max(0,(g.time<45?45:g.time<245?245:325)-g.time));
  String phase=g.time<45?"Gather":g.time<245?"Closing":g.time<325?"Final circle":"Refuge closed";
  box(C-110,79,220,26,INK);
  label(phase+(leftTime>0?"   "+leftTime/60+":"+(leftTime%60<10?"0":"")+leftTime%60:""),C,92,15,danger?RED:GOLD);
  canvas.restore();
  if(stats){box(12,142,100,29,INK);label(fps+" draws/s",62,156,14,MINT);}
  box(C-131,435,262,41,0xe3091820);
  label("HP "+(int)ceil(h.hp)+"     STA "+(int)ceil(h.energy)+(h.vest?"    VEST":"")+(h.shield>0?"    ◇ "+(int)ceil(h.shield):""),C,446,15,PAPER);
  box(C-124,457,2.48f*h.hp,8,h.hp<30?RED:MINT);box(C-124,468,2.48f*h.energy,5,GOLD);
  if(h.heal>0||!h.bare&&h.weapon==3&&h.arrows==0||h.riding){
   float hintY=h.riding?100:406;box(C-113,hintY-14,226,28,INK);
   label(h.heal>0?"Healing":h.riding?(h.mount==3?"Steer  /  Exit to wade":h.mount!=2?"Drag stick to drive":g.recharge>0?"Pulse   "+(int)ceil(g.recharge)+" s":h.energy<22?"Recovering":"Steer   /   Pulse"):"No arrows  /  Swap weapon",C,hintY,13,GOLD);
  }
  if(g.fire||h.delay>0){
   box(C-38,288,76,4,INK);box(C-38,288,76*(1-min(1,h.delay/h.recovery())),4,GOLD);
  }
  float x=move<0?(left?W-117:117):mx,y=move<0?397:my;
  dot(x,y,57,0x66091c28);p.setStyle(Paint.Style.STROKE);p.setStrokeWidth(1.4f);dot(x,y,56,0x82ffffff);
  p.setStyle(Paint.Style.FILL);dot(x+g.moveX*46,y-g.moveZ*46,23,0xb2ffffff);dot(x+g.moveX*46,y-g.moveZ*46,18,0xbe293c42);
  line(C-9,270,C+9,270,4,INK);line(C,261,C,279,4,INK);line(C-8,270,C+8,270,2,PAPER);line(C,262,C,278,2,PAPER);
  if(h.hit>0||danger)box(C-124,435,248,3,RED);
 }
 // UI-thread snapshot. Changes to the touch layout also invalidate immediately.
 Match lastGame;Match.Item lastPrompt;
 int lastSecond,lastRadius,lastAlive,lastRate;
 float lastX,lastZ,lastYaw,lastHp,lastEnergy;
 boolean wasActive;
 boolean needsPaint(Match g){
  Match.Unit h=g.hero;
  boolean active=g.time<swapUntil||g.flight!=0||move>=0||look>=0||attack>=0||g.fire||
    h.delay>0||h.attack>0||g.ping>0||h.hit>0||h.heal>0||h.riding||
    h.dist(g.cx,g.cz)>g.radius||h.speed>.01f;
  int second=(int)g.time,radius=(int)g.radius,rate=stats?fps:0;
  Match.Item prompt=active?null:g.nearest(h,2.78f);
  boolean dirty=active||wasActive||lastGame!=g||lastPrompt!=prompt||
   second!=lastSecond||radius!=lastRadius||lastAlive!=g.alive||rate!=lastRate||
   lastX!=h.x||lastZ!=h.z||lastYaw!=g.yaw||lastHp!=h.hp||lastEnergy!=h.energy;
  wasActive=active;lastGame=g;lastPrompt=prompt;lastAlive=g.alive;
  lastSecond=second;lastRadius=radius;lastRate=rate;
  lastX=h.x;lastZ=h.z;lastYaw=g.yaw;lastHp=h.hp;lastEnergy=h.energy;
  return dirty;
 }
 protected void onDraw(Canvas out){
  ratio=getHeight()/540f;if(ratio==0)return;W=getWidth()/ratio;C=W/2;
  if(page==CAMP&&app.stage.ready==null){
   canvas=out;out.save();out.scale(ratio,ratio);canvas.drawColor(INK);
   label("RANBHOOMI",C,244,40,GOLD);label("Preparing the valley",C,300,16,PAPER);
   out.restore();canvas=null;postInvalidateDelayed(90);return;
  }
  if(app.profile&&page==CAMP){int[] origin=new int[2];getLocationOnScreen(origin);android.util.Log.i("Dhara","ENTER_AT "+(origin[0]+Math.round(getWidth()-197*ratio))+" "+(origin[1]+Math.round(419*ratio)));}

  long start=app.profile?System.nanoTime():0;
  out.save();out.scale(ratio,ratio);canvas=out;layout(-1);canvas=null;out.restore();
  if(app.profile)app.stage.hudUs+=(System.nanoTime()-start)/1000;
 }
 public boolean onTouchEvent(MotionEvent e){
  if(app.trial!=null||ratio<=0)return true;
  int a=e.getActionMasked(),j=e.getActionIndex(),id=e.getPointerId(j);
  Match g=app.game;
  if(a==MotionEvent.ACTION_CANCEL){clear();return true;}
  if(a==0||a==5){if(a==0)requestUnbufferedDispatch(e);tx=e.getX(j)/ratio;ty=e.getY(j)/ratio;layout(id);}
  if(a==1||a==6){
   if(id==owner){android.util.Log.i("Dhara","LAYOUT "+drag+" x="+padX[drag]);drag=owner=-1;}
   if(id==attack){android.util.Log.i("Dhara","ATTACK_UP");attack=-1;g.fire=false;}
   if(id==move){if(Match.length(g.moveX,g.moveZ)>.1f)android.util.Log.i("Dhara","MOVE_OK");move=-1;g.moveX=g.moveZ=0;}
   if(id==look){android.util.Log.i("Dhara","LOOK_UP");look=-1;}
  }
  if(a==2)for(int i=0;i<e.getPointerCount();i++){
   float x=e.getX(i)/ratio,y=e.getY(i)/ratio;
   if(page==EDIT&&e.getPointerId(i)==owner)position(x+grabX,y+grabY);
   if(e.getPointerId(i)==move){
    float radius=Match.length(x-mx,y-my);
    float gain=min(1,max(0,(radius-3)/44))/max(1,radius);
    g.moveX=(x-mx)*gain;g.moveZ=(my-y)*gain;
   }
   if(e.getPointerId(i)==look){
    float f=(.0014f+sensitivity*.00071f)*(g.aim?.49f:1);
    g.yaw+=(x-lx)*f;g.pitch=max(-.24f,min(.86f,g.pitch+(y-ly)*f));lx=x;ly=y;
   }
  }
  if(a!=MotionEvent.ACTION_MOVE||page!=PLAY)invalidate();return true;
 }
}
