package game.dhara;
import android.app.Activity;
import android.os.Bundle;
import android.opengl.GLSurfaceView;
import android.view.*;
import android.util.Log;
import java.io.*;

public final class Main extends Activity implements Choreographer.FrameCallback {
 volatile Trial trial;String report;
 protected void onActivityResult(int request,int result,android.content.Intent data){
  super.onActivityResult(request,result,data);
  if(request==41&&result==RESULT_OK&&data!=null&&data.getData()!=null&&report!=null){
   String snapshot=report;
   new Thread(()->{
    try(OutputStream out=getContentResolver().openOutputStream(data.getData(),"wt")){
     if(out==null)throw new IOException();out.write(snapshot.getBytes(java.nio.charset.StandardCharsets.UTF_8));
    }catch(Exception ex){runOnUiThread(()->android.widget.Toast.makeText(this,"Report could not be saved",1).show());}
   }).start();
  }
 }
 Match game; Basin basin; Stage stage; Hud hud; GLSurfaceView panel;
 long last,due,paint;boolean profile; int probe;
 int previewItem(){int id=profile?getIntent().getIntExtra("preview",0):0;return Match.equipable(id)?id:0;}
 byte[] bytes(String path){
  try(InputStream stream=getAssets().open(path);ByteArrayOutputStream out=new ByteArrayOutputStream()){
   byte[] buffer=new byte[32768];
   for(int n;(n=stream.read(buffer))!=-1;)out.write(buffer,0,n);
   return out.toByteArray();
  }catch(IOException e){throw new IllegalStateException(path,e);}
 }
 @Override public void onTrimMemory(int level){
  super.onTrimMemory(level);
  if(stage!=null&&level>=TRIM_MEMORY_RUNNING_LOW)stage.trimUntil=System.nanoTime()+30000000000L;
 }
 protected void onCreate(Bundle state){
  super.onCreate(state);
  profile=android.os.Build.SUPPORTED_ABIS[0].equals("x86_64")&&getIntent().getBooleanExtra("profile",false);
  basin=new Basin(bytes("basin"));game=new Match(basin,3,0,5);hud=new Hud(this);foley=new Foley(this);
  if(profile)probe=getIntent().getIntExtra("probe",0);
  if(profile)game.hero.weapon=previewItem();
  if(profile)hud.quality=Math.max(0,Math.min(2,getIntent().getIntExtra("tier",0)));
  panel=new GLSurfaceView(this);panel.setEGLContextClientVersion(3);panel.setEGLConfigChooser(8,8,8,8,24,0);
  panel.setPreserveEGLContextOnPause(true);stage=new Stage(this);
  panel.setRenderer(stage);panel.setRenderMode(GLSurfaceView.RENDERMODE_WHEN_DIRTY);
  android.widget.FrameLayout layout=new android.widget.FrameLayout(this);layout.addView(panel);layout.addView(hud);
  setContentView(layout);getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
  getWindow().getDecorView().setSystemUiVisibility(5894);configure();
 }
 void configure(){
  android.util.DisplayMetrics d=new android.util.DisplayMetrics();getWindowManager().getDefaultDisplay().getRealMetrics(d);
  int h=Math.min(d.heightPixels,d.widthPixels),v=Math.min(h,new int[]{450,540,720}[hud.quality]);
  if(profile&&getIntent().getBooleanExtra("reference",false))v=324;
  panel.getHolder().setFixedSize(v*Math.max(d.widthPixels,d.heightPixels)/h,v);
 }
 @Override public void onBackPressed(){if(trial!=null)trial.finish(false);else hud.back();}
 protected void onResume(){super.onResume();panel.onResume();last=due=paint=0;stage.restarted=true;Choreographer.getInstance().postFrameCallback(this);}
 Foley foley;
 android.media.ToneGenerator tone;
 void chime(){
  if(hud.volume==0)return;
  try{
   if(tone==null)tone=new android.media.ToneGenerator(android.media.AudioManager.STREAM_MUSIC,hud.volume*9);
   tone.startTone(android.media.ToneGenerator.TONE_PROP_ACK,130);
  }catch(RuntimeException unavailable){hud.playSoundEffect(android.view.SoundEffectConstants.CLICK);}
 }
 protected void onPause(){if(trial!=null)trial.finish(false);if(tone!=null){tone.release();tone=null;}Choreographer.getInstance().removeFrameCallback(this);foley.pause();hud.pause();panel.onPause();super.onPause();}
 protected void onDestroy(){foley.close();stage.stop();super.onDestroy();}
 public void doFrame(long now){
  Choreographer.getInstance().postFrameCallback(this);
  long elapsed=last==0?0:now-last;float dt=Math.min(.15f,elapsed*1e-9f);last=now;
  long start=System.nanoTime();int steps=0;
  if(trial!=null&&hud.page==Hud.PLAY){
   game.accum+=dt;
   while(game.accum>=1f/60){trial.tick(game);game.accum-=1f/60;}
   if(game.time>=36)trial.finish(true);
  }else if(hud.page==Hud.PLAY){
   int before=game.impactSequence;float level=game.hero.level;int prior=game.flight;
   int contact=game.stepSerial,sound=game.soundSerial;
   steps=game.advance(elapsed,profile&&probe>=3&&probe<19);
   foley.update(game,contact,sound,before);
   if(profile&&game.impactSequence!=before)android.util.Log.i("Dhara","IMPACT "+game.hero.weapon);
   if(profile&&level!=game.hero.level&&getIntent().getBooleanExtra("gallery",false))android.util.Log.i("Dhara","STAIR_HEIGHT "+game.hero.level);
   if(profile&&game.hero.level>=3.19f&&level<3.19f)android.util.Log.i("Dhara","UPSTAIRS");
   if(prior!=0&&game.flight==0){hud.attack=-1;game.fire=false;android.util.Log.i("Dhara","LANDED alive="+game.alive);
    android.util.Log.i("Dhara",game.marked?"CHART_LAND":"FREE_LAND");
    if(profile&&game.marked)android.util.Log.i("Dhara","PIN_ARRIVAL "+game.hero.dist(game.markX,game.markZ));}
   if(game.over())hud.result();
  }
  if(hud.page==Hud.LOAD&&stage.ready==game)hud.enter(Hud.PLAY);
  boolean playing=hud.page==Hud.PLAY||hud.page==Hud.LOAD;
  if(now-paint>=32500000L){paint=now;hud.fps=stage.fps;if(hud.page==Hud.PLAY&&probe!=9&&(probe==10||hud.needsPaint(game)))hud.invalidate();}
  if(profile)stage.simMicros+=(System.nanoTime()-start)/1000;
  int cap=playing?hud.cap:stage.ready!=game?30:hud.page==Hud.CAMP?15:6;
  if(playing&&profile&&getIntent().getBooleanExtra("slowView",false))cap=10;
  long interval=1000000000L/cap;
  if(now+500000<due&&due-now<=interval)return;
  due=(due==0||now-due>interval?now:due)+interval;
  long capture=profile?System.nanoTime():0;
  stage.submit(game,hud,now);panel.requestRender();
  if(profile)stage.rigUs+=(System.nanoTime()-capture)/1000;
 }
}
