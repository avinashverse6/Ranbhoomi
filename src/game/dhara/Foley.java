package game.dhara;
import android.media.*;
import android.content.res.AssetFileDescriptor;

// Owned by the UI loop. Only play contacts that occurred during the current update.
final class Foley {
 private SoundPool pool;
 private final int[] ids=new int[11];
 private int ready,reported;
 private final Main app;
 private boolean alternate,mounted;
 Foley(Main activity){
  app=activity;
  try{
   pool=new SoundPool.Builder().setMaxStreams(5).setAudioAttributes(new AudioAttributes.Builder()
    .setUsage(AudioAttributes.USAGE_GAME).setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build()).build();
   pool.setOnLoadCompleteListener((p,id,status)->{
    if(p!=pool||status!=0)return;
    for(int i=0;i<ids.length;i++)if(ids[i]==id)ready|=1<<i;
    if(app.profile&&ready==(1<<ids.length)-1)android.util.Log.i("Dhara","FOLEY_READY");
   });
   for(int i=0;i<ids.length;i++)try(AssetFileDescriptor fd=app.getAssets().openFd("cue"+i+".wav")){
    ids[i]=pool.load(fd,1);
   }
  }catch(java.io.IOException|RuntimeException unavailable){close();}
 }
 void play(int i,float amount){
  if((ready&(1<<i))==0||app.hud.volume==0||pool==null)return;
  float gain=.15f*app.hud.volume*amount;
  if(i<2)alternate=!alternate;
  int stream=pool.play(ids[i],gain,gain,i<2?1:2,0,i<2&&alternate?.94f:1);
  if(stream>0&&app.profile&&(reported&(1<<i))==0){
   reported|=1<<i;android.util.Log.i("Dhara","FOLEY_STREAM "+i);
  }
 }
 void update(Match m,int steps,int effects,int hits){
  if(!mounted&&m.hero.riding&&m.hero.mount==0)play(7,.65f);
  mounted=m.hero.riding;
  if(steps!=m.stepSerial)play(m.hero.riding?1:0,m.hero.low?.23f:.46f);
  if(effects!=m.soundSerial)play(m.cue,.8f);
  if(hits!=m.impactSequence)play(8,.39f);
 }
 void pause(){if(pool!=null)pool.autoPause();}
 void close(){if(pool!=null){pool.release();pool=null;}}
}
