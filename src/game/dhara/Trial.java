package game.dhara;
import static android.opengl.GLES30.*;
import android.app.AlertDialog;
import java.util.Arrays;

final class Trial {
 static native long stamp(long op);
 final Main app;
 volatile int phase;
 int n;long pssA,pssB;boolean supported,opened;
 final long[] callback=new long[4096],ids=new long[4096],present=new long[4096];
 final int[] route=new int[4096];
 String caps;
 Trial(Main a){app=a;}
 void start(){
  app.game=new Match(app.basin,71,0,79);app.hud.enter(Hud.LOAD);
  app.trial=this;app.due=0;
 }
 void tick(Match g){
  float t=g.time;
  if(t<9){
   if(t>=2){phase=1;g.moveX=.29f;g.moveZ=.94f;}
  }else{
   if(phase==1){
    phase=2;g.hero.x=-136;g.hero.z=24;g.yaw=0;g.pitch=.13f;g.moveX=g.moveZ=0;
    pssA=android.os.Debug.getPss();
   }
   if(t>=11&&phase==2)phase=3;
   if(t>=18&&phase==3){phase=4;pssB=android.os.Debug.getPss();}
  }
  g.hero.hp=100;g.tick(1f/60);
 }
 void frame(Stage s){
  if(!opened){
   opened=true;
   try{System.loadLibrary("timing");supported=stamp(-2)==1;}catch(UnsatisfiedLinkError noLibrary){supported=false;}
   caps="GLES "+glGetString(GL_VERSION)+" / "+glGetString(GL_RENDERER)+"\n"+s.width+"x"+s.height+" tier "+app.hud.quality+" cap "+app.hud.cap+" maxTex "+glGetInteger(GL_MAX_TEXTURE_SIZE)+" units "+glGetInteger(GL_MAX_TEXTURE_IMAGE_UNITS)+"\nETC2 core GLES3, current RGBA8, display query "+supported;
  }
  int p=phase;
  if(n==ids.length)return;
  if(n>=6&&supported&&ids[n-6]>=0)present[n-6]=stamp(ids[n-6]);
  callback[n]=System.nanoTime();route[n]=p;ids[n]=supported?stamp(-1):-1;n++;
 }
 int glGetInteger(int key){int[] a={0};glGetIntegerv(key,a,0);return a[0];}
 String stats(int p,long[] times){
  long first=0,last=0;long[] gap=new long[n];int k=0;
  for(int i=0;i<n;i++)if(route[i]==p&&times[i]>last){
   if(last!=0)gap[k++]=times[i]-last;else first=times[i];last=times[i];
  }
  if(k<2)return "unavailable";
  Arrays.sort(gap,0,k);
  return String.format(java.util.Locale.ROOT,"%d frames %.2f/s gaps %.1f/%.1f/%.1f ms",k+1,k*1e9/(last-first),gap[(k-1)/2]/1e6,gap[(int)Math.ceil(k*.95)-1]/1e6,gap[(int)Math.ceil(k*.99)-1]/1e6);
 }
 void finish(boolean show){
  app.trial=null;app.hud.camp();
  app.panel.queueEvent(()->{
   if(supported){
    for(int i=Math.max(0,n-6);i<n;i++)if(ids[i]>=0)present[i]=stamp(ids[i]);
    stamp(-3);
   }
   if(!show)return;

   String summary=caps+"\nPSS snapshots KiB "+pssA+" / "+pssB+"\nGaps p50/p95/p99";
   for(int p:new int[]{1,3})summary+=(p==1?"\nMove":"\nCrowd")+" displayed "+stats(p,present)+"\nGL callbacks "+stats(p,callback);
   StringBuilder b=new StringBuilder(summary).append("\nphase,callback_ns,frame_id,present_ns (0 missing)\n");
   for(int i=0;i<n;i++)b.append(route[i]).append(',').append(callback[i]).append(',').append(ids[i]).append(',').append(present[i]).append('\n');
   String title=summary;
   // Keep one private offline record. Never back it up or upload it.
   try{
    byte[] raw=b.toString().getBytes(java.nio.charset.StandardCharsets.UTF_8);
    java.io.File file=new java.io.File(app.getFilesDir(),"last-trial.txt");
    java.nio.file.Files.write(file.toPath(),raw);
    if(java.util.Arrays.equals(raw,java.nio.file.Files.readAllBytes(file.toPath())))
     android.util.Log.i("Dhara","TRIAL_FILE_OK "+n);
   }catch(java.io.IOException ignored){/* system picker remains available */}

   app.runOnUiThread(()->{
    if(app.isFinishing()||app.isDestroyed())return;
    app.report=b.toString();
    android.util.Log.i("Dhara","TRIAL_DONE "+title.substring(title.indexOf("PSS snapshots")));
    showReport(app,title);
   });
  });
 }
 static void showReport(Main app,String title){
    new AlertDialog.Builder(app).setTitle("Valley benchmark").setMessage(title).setNegativeButton("Close",null).setPositiveButton("Save report",(d,w)->app.startActivityForResult(new android.content.Intent(android.content.Intent.ACTION_CREATE_DOCUMENT).setType("text/plain").putExtra(android.content.Intent.EXTRA_TITLE,"Valley-report.txt"),41)).show();
 }
 static void reopen(Main app){
  new Thread(()->{
   try{
    String saved=new String(java.nio.file.Files.readAllBytes(new java.io.File(app.getFilesDir(),"last-trial.txt").toPath()),java.nio.charset.StandardCharsets.UTF_8);
    int end=saved.indexOf("\nphase,");
    if(end<0)throw new java.io.IOException();
    app.runOnUiThread(()->{
     if(app.isFinishing()||app.isDestroyed())return;
     app.report=saved;showReport(app,saved.substring(0,end));
     android.util.Log.i("Dhara","REPORT_REOPENED");
    });
   }catch(java.io.IOException ex){
    app.runOnUiThread(()->android.widget.Toast.makeText(app,"Run Benchmark to create a report",0).show());
   }
  }).start();
 }
}
