package game.dhara;
import static android.opengl.GLES30.*;
import android.app.AlertDialog;
import java.util.Arrays;

final class Trial {
 static native long stamp(long op);
 // Optional EXT_disjoint_timer_query. Never wait for a result or confuse
 // elapsed GL work with display timestamps. One immutable owner per context.
 static final int TIME_ELAPSED=0x88BF,DISJOINT=0x8FBB,COUNTER_BITS=0x8864;
 final int[] queries=new int[12],owner=new int[12],value=new int[1];
 final long[] gpu=new long[8192];
 final int[] missing=new int[8192];
 int issued=-1,collected,disjoints;
 boolean timing;
 Object context;
 void beginScene(Stage stage,int holes){
  if(n<=0||n>gpu.length)return;
  missing[n-1]=holes;
  if(!timing||context!=stage.survey)return;
  int slot=n%queries.length;
  poll(slot);
  if(owner[slot]!=0)return;
  glBeginQuery(TIME_ELAPSED,queries[slot]);issued=slot;
 }
 void endScene(){
  if(issued<0)return;
  glEndQuery(TIME_ELAPSED);
  owner[issued]=n;issued=-1;
 }
 void poll(int slot){
  glGetIntegerv(DISJOINT,value,0);
  if(value[0]!=0){
   // Discard every outstanding sample spanning a discontinuity.
   Arrays.fill(owner,0);disjoints++;return;
  }
  if(owner[slot]==0)return;
  glGetQueryObjectuiv(queries[slot],GL_QUERY_RESULT_AVAILABLE,value,0);
  if(value[0]==0)return;
  glGetQueryObjectuiv(queries[slot],GL_QUERY_RESULT,value,0);
  long ns=Integer.toUnsignedLong(value[0]);
  if(ns>0&&ns<0xffffffffL){gpu[owner[slot]-1]=ns;collected++;}
  owner[slot]=0;
 }
 final Main app;
 volatile int phase;
 int n;long pssA,pssB;boolean supported,opened;
 final long[] callback=new long[8192],ids=new long[8192],present=new long[8192];
 final int[] route=new int[8192];
 String caps;
 Trial(Main a){app=a;}
 void start(){
  app.game=new Match(app.basin,71,0,79);app.hud.enter(Hud.LOAD);
  app.game.comparison=true;
  app.trial=this;app.cadence.reset();
 }
 static final String[] zones={"Town","Orchard","Field","Pass","River","Crowd"};
 static final float[] east={-350,425,-136,371,-63,-136},north={-186,196,24,653,-82,24};
 final long[] pss=new long[6];
 final long[] samples=new long[8192*10];
 int ticks;
 void tick(Match g){
  // A camera rail for residency tests, independent of collision and user controls.
  int segment=Math.min(5,ticks/360),i=ticks%360;
  if(i==70)pss[segment]=android.os.Debug.getPss();
  phase=segment+1;
  float delta=segment==5?0:i*.09f;
  g.hero.x=east[segment]+delta;g.hero.z=north[segment]+delta;
  g.yaw=segment==5?0:.7853982f;g.pitch=.13f;
  g.hero.hp=100;g.time=++ticks/60f;
 }
 void record(long cpu,long wall,long upload,int calls,int triangles,int shown,int rejected,long tex,long geo,long chunk){
  if(n<1||n>ids.length)return;
  int base=10*(n-1);
  samples[base+0]=cpu;samples[base+1]=wall;samples[base+2]=upload;samples[base+3]=calls;samples[base+4]=triangles;
  samples[base+5]=shown;samples[base+6]=rejected;samples[base+7]=tex;samples[base+8]=geo;samples[base+9]=chunk;
 }
 void frame(Stage s){
  if(!opened){
   opened=true;
   try{System.loadLibrary("timing");supported=stamp(-2)==1;}catch(UnsatisfiedLinkError noLibrary){supported=false;}
   context=s.survey;
   if((" "+glGetString(GL_EXTENSIONS)+" ").contains(" GL_EXT_disjoint_timer_query ")){
    glGetQueryiv(TIME_ELAPSED,COUNTER_BITS,value,0);
    if(value[0]>0){
     glGenQueries(queries.length,queries,0);
     glGetIntegerv(DISJOINT,value,0);timing=true;
    }
   }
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
  int tail=(k+99)/100,slow=0;long sum=0;
  for(int i=0;i<k;i++){if(i>=k-tail)sum+=gap[i];if(gap[i]>50000000L)slow++;}
  long p95=gap[(int)Math.ceil(k*.95)-1];
  return String.format(java.util.Locale.ROOT,"%d frames %.2f/s 1%%low %.2f/s gaps %.1f/%.1f/%.1f ms >50ms %d strict<33ms %s",k+1,k*1e9/(last-first),tail*1e9/sum,gap[(k-1)/2]/1e6,p95/1e6,gap[(int)Math.ceil(k*.99)-1]/1e6,slow,p95<33000000L);
 }
 void finish(boolean show){
  app.trial=null;app.hud.camp();
  app.panel.queueEvent(()->{
   if(supported){
    for(int i=Math.max(0,n-6);i<n;i++)if(ids[i]>=0)present[i]=stamp(ids[i]);
    stamp(-3);
   }
   if(timing&&context==app.stage.survey){
    for(int i=0;i<queries.length;i++)poll(i);
    glDeleteQueries(queries.length,queries,0);
   }
   if(!show)return;

   String summary=caps+"\nPSS snapshots KiB "+Arrays.toString(pss)+"\nGaps p50/p95/p99. Callbacks are proxies. GPU elapsed samples "+collected+" / "+n+" (0 unavailable), disjoints "+disjoints;
   for(int p=1;p<=6;p++)summary+="\n"+zones[p-1]+" displayed "+stats(p,present)+"\nGL callbacks "+stats(p,callback);
   StringBuilder b=new StringBuilder(summary).append("\nphase,callback_ns,frame_id,present_ns_zero_missing,render_thread_cpu_ns,render_wall_ns,upload_ns,draws,triangles,shown_instances,rejected_instances,texture_payload_bytes,geometry_payload_bytes,max_chunk_request_to_resident_ns,gpu_scene_ns_zero_missing,incomplete_cells\n");
   for(int i=0;i<n;i++){
    b.append(route[i]).append(',').append(callback[i]).append(',').append(ids[i]).append(',').append(present[i]);
    for(int j=0;j<10;j++)b.append(',').append(samples[10*i+j]);b.append(',').append(gpu[i]).append(',').append(missing[i]).append('\n');
   }
   String title=summary;
   if(app.profile){
    StringBuilder line=new StringBuilder(3000);
    for(int i=0;i<n;i++){
     line.append("RAIL ").append(route[i]).append(',').append(callback[i]).append(',').append(present[i]);
     for(int j=0;j<10;j++)line.append(',').append(samples[10*i+j]);
     line.append(',').append(gpu[i]).append(',').append(missing[i]).append(';');
     if(line.length()>2500||i==n-1){
      android.util.Log.i("Dhara",line.toString());line.setLength(0);
      android.os.SystemClock.sleep(16);
     }
    }
   }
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
    new AlertDialog.Builder(app).setTitle("Valley benchmark").setMessage(title).setNeutralButton("Share summary",(d,w)->app.startActivity(android.content.Intent.createChooser(new android.content.Intent(android.content.Intent.ACTION_SEND).setType("text/plain").putExtra(android.content.Intent.EXTRA_TEXT,title),"Share benchmark"))).setNegativeButton("Close",null).setPositiveButton("Save report",(d,w)->app.startActivityForResult(new android.content.Intent(android.content.Intent.ACTION_CREATE_DOCUMENT).setType("text/plain").putExtra(android.content.Intent.EXTRA_TITLE,"Valley-report.txt"),41)).show();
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
