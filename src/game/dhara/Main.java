package game.dhara;
import android.app.Activity;
import java.io.InputStream;import java.io.DataInputStream;import java.io.IOException;
import java.nio.ByteBuffer;
import java.util.HashMap;import java.util.Map;import java.util.ArrayList;
import android.os.Bundle;
import android.view.*;
import android.util.Log;
import com.google.android.filament.*;
import com.google.android.filament.gltfio.*;
public final class Main extends Activity implements SurfaceHolder.Callback,Choreographer.FrameCallback {
 boolean reference,profile,lab;
 volatile int probeMode;
 Replay replay;
 @Override public boolean dispatchKeyEvent(KeyEvent e){
  if(lab&&e.getKeyCode()==KeyEvent.KEYCODE_SPACE){
   if(e.getAction()==KeyEvent.ACTION_UP){
    probeMode++;
    if(replay==null){
     view.setVisibleLayers(255,probeMode==1||probeMode==2?2:probeMode==3?4:255);
     view.setPostProcessingEnabled(probeMode!=2&&probeMode!=4);
     Log.i("Dhara","PASS "+probeMode);
    }
   }
   return true;
  }
  return super.dispatchKeyEvent(e);
 }
 boolean light(){return hud.quality==0;}

 Engine engine;Renderer renderer;Camera camera;Scene scene;SwapChain chain;
 com.google.android.filament.View view;
 AssetLoader loader;ResourceLoader resources;UbershaderProvider materials;
 Match game; Basin basin; Stage stage; Hud hud;
 long lastTime; int width,height;boolean ready;
 final java.util.concurrent.ExecutorService io=java.util.concurrent.Executors.newSingleThreadExecutor();
 java.util.concurrent.Future<ByteBuffer> pending;
 ResourceLoader terrain;
 FilamentAsset incoming;
 int reading=-1;
 long due,sample;
 int submits;
 ByteBuffer buffer(String file){
  return buffer(file,false);
 }
 ByteBuffer buffer(String file,boolean lit){
  byte[] raw=bytes(file);
  if(lit){
   // Disable just the prelit material extension for the comparison or Detail.
   // Never interpret or re-encode the binary section.
   int n=ByteBuffer.wrap(raw).order(java.nio.ByteOrder.LITTLE_ENDIAN).getInt(12);
   if(n<0||n>raw.length-20)throw new IllegalStateException("Invalid district");
   java.nio.charset.Charset charset=java.nio.charset.StandardCharsets.UTF_8;
   String key="\"extensions\":{\"KHR_materials_unlit\":{}}";
   String header=new String(raw,20,n,charset);
   if(header.contains(key)){
    byte[] changed=header.replace(key,"\"extras\"    :{\"KHR_materials_unlit\":{}}").getBytes(charset);
    if(changed.length!=n)throw new IllegalStateException("Header length");
    System.arraycopy(changed,0,raw,20,n);
   }
  }
  ByteBuffer data=ByteBuffer.allocateDirect(raw.length);data.put(raw);data.flip();return data;
 }
 void supply(ResourceLoader target,FilamentAsset asset){
  for(String uri:asset.getResourceUris()){
   if(!uri.matches("tex-[0-9a-f]{64}[.](png|ktx2)"))throw new IllegalStateException("Unknown texture");
   if(!target.hasResourceData(uri))target.addResourceData(uri,buffer(uri));
  }
 }
 boolean streamCell(int requested){
  if(reading<0){
   if(requested<0)return true;
   reading=requested;
   boolean lit=reference||!light();
   pending=io.submit(()->buffer(requested+".glb",lit));return false;
  }
  if(incoming==null){
   if(!pending.isDone())return false;
   try{incoming=loader.createAsset(pending.get());}
   catch(Exception ex){throw new IllegalStateException("District read",ex);}
   pending=null;
   if(incoming==null)throw new IllegalStateException("District mesh");
   supply(terrain,incoming);
   if(!terrain.asyncBeginLoad(incoming))throw new IllegalStateException("District resources");
  }
  terrain.asyncUpdateLoad();
  if(terrain.asyncGetLoadProgress()<1)return false;
  if(!discard&&reading==requested){
   incoming.releaseSourceData();
   attach(Integer.toString(reading),incoming);
  }else loader.destroyAsset(incoming);
  incoming=null;reading=-1;discard=false;
  return requested<0||pool.containsKey(Integer.toString(requested));
 }
 int cam,frames,sun;Skybox sky;Texture skyTexture;IndirectLight ambient;
 final Map<String,FilamentAsset> pool=new HashMap<>();
 byte[] bytes(String name){
  try(DataInputStream in=new DataInputStream(getAssets().open(name))){
   byte[] data=new byte[in.available()];in.readFully(data);return data;
  }catch(IOException e){throw new IllegalStateException(e);}
 }
 FilamentInstance instance(String name){
  if(!pool.containsKey(name))return load(name).getInstance();
  FilamentInstance copy=loader.createInstance(pool.get(name));
  scene.addEntities(copy.getEntities());return copy;
 }
 FilamentAsset load(String name){
  FilamentAsset asset=loader.createAsset(buffer(name+".glb"));
  if(asset==null)throw new IllegalStateException("Asset "+name);
  supply(resources,asset);resources.loadResources(asset);
  return attach(name,asset);
 }
 FilamentAsset attach(String name,FilamentAsset asset){
   pool.put(name,asset);
   RenderableManager render=engine.getRenderableManager();
   for(int entity:asset.getRenderableEntities()){
    int handle=render.getInstance(entity);
    if(lab&&Character.isDigit(name.charAt(0)))render.setLayerMask(handle,255,2);
    render.setCastShadows(handle,true);render.setReceiveShadows(handle,true);
   }
   scene.addEntities(asset.getEntities());return asset;
 }
 void drop(String name){
  FilamentAsset asset=pool.remove(name);scene.removeEntities(asset.getEntities());loader.destroyAsset(asset);
 }
 void place(int id,float x,float y,float z,float yaw,float scale){
  float[] m=stage.scratch;android.opengl.Matrix.setIdentityM(m,0);
  android.opengl.Matrix.translateM(m,0,x,y,-z);android.opengl.Matrix.rotateM(m,0,-yaw,0,1,0);
  android.opengl.Matrix.scaleM(m,0,scale,scale,scale);
  TransformManager tm=engine.getTransformManager();tm.setTransform(tm.getInstance(id),m);
 }
 protected void onCreate(Bundle state){
  super.onCreate(state);
  profile=android.os.Build.SUPPORTED_ABIS[0].equals("x86_64")&&getIntent().getBooleanExtra("profile",false);
  reference=profile&&getIntent().getBooleanExtra("reference",false);
  lab=profile&&getIntent().getBooleanExtra("lab",false);
  if(lab&&getIntent().getBooleanExtra("direct",false)){
   basin=new Basin(bytes("basin"));game=new Match(basin,71,0,15);hud=new Hud(this);hud.enter(Hud.PLAY);
   replay=new Replay(this);
   android.widget.FrameLayout layout=new android.widget.FrameLayout(this);layout.addView(replay);layout.addView(hud);
   setContentView(layout);getWindow().getDecorView().setSystemUiVisibility(5894);return;
  }
  Gltfio.init();
  engine=Engine.create(Engine.Backend.OPENGL);
  renderer=engine.createRenderer();scene=engine.createScene();view=engine.createView();
  cam=EntityManager.get().create();camera=engine.createCamera(cam);
  view.setCamera(camera);view.setScene(scene);view.setPostProcessingEnabled(true);
  view.setAntiAliasing(com.google.android.filament.View.AntiAliasing.FXAA);
  com.google.android.filament.View.FogOptions mist=new com.google.android.filament.View.FogOptions();
  mist.enabled=true;mist.distance=19;mist.density=.011f;mist.heightFalloff=.0001f;mist.maximumOpacity=.86f;
  mist.cutOffDistance=195;mist.color=new float[]{.48f,.60f,.68f};view.setFogOptions(mist);
  byte[] cloud=bytes("sky");
  ByteBuffer faces=ByteBuffer.allocateDirect(cloud.length);faces.put(cloud);faces.flip();
  skyTexture=new Texture.Builder().width(512).height(512).levels(1)
    .sampler(Texture.Sampler.SAMPLER_CUBEMAP).format(Texture.InternalFormat.RGBA8).build(engine);
  int face=512*512*4;
  skyTexture.setImage(engine,0,new Texture.PixelBufferDescriptor(faces,Texture.Format.RGBA,Texture.Type.UBYTE),
      new int[]{0,face,2*face,3*face,4*face,5*face});
  sky=new Skybox.Builder().environment(skyTexture).build(engine);scene.setSkybox(sky);
  materials=new UbershaderProvider(engine);
  loader=new AssetLoader(engine,materials,EntityManager.get());resources=new ResourceLoader(engine);terrain=new ResourceLoader(engine);
  ambient=new IndirectLight.Builder().irradiance(1,new float[]{.84f,.88f,1}).intensity(24500).build(engine);scene.setIndirectLight(ambient);
  sun=EntityManager.get().create();
  LightManager.ShadowOptions shadows=new LightManager.ShadowOptions();
  shadows.mapSize=1024;shadows.shadowFar=34;view.setShadowingEnabled(true);
  new LightManager.Builder(LightManager.Type.SUN).direction(.55f,-.76f,-.35f).color(1,.91f,.78f)
    .intensity(81000).castShadows(true).shadowOptions(shadows).build(engine,sun);
  scene.addEntity(sun);camera.setExposure(15,1f/125,100);
  basin=new Basin(bytes("basin"));stage=new Stage(this);
  game=new Match(basin,3,0,5);hud=new Hud(this);
  panel=new SurfaceView(this);panel.getHolder().addCallback(this);
  android.widget.FrameLayout layout=new android.widget.FrameLayout(this);layout.addView(panel);layout.addView(hud);
  setContentView(layout);getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
  getWindow().getDecorView().setSystemUiVisibility(5894);
  configure();
  if(lab)hud.start();
 }
 SurfaceView panel;
 int configured=-1;
 boolean discard;
 void configure(){
  if(configured>=0&&(configured==0)!=(hud.quality==0)){
   Districts ds=stage.districts;
   for(int i=0;i<400;i++)if(ds.resident[i]){drop(Integer.toString(i));ds.resident[i]=false;}
   discard=reading>=0;ready=false;
  }
  configured=hud.quality;
  view.setShadowingEnabled(hud.quality==2);
  view.setAntiAliasing(hud.quality==0?com.google.android.filament.View.AntiAliasing.NONE:com.google.android.filament.View.AntiAliasing.FXAA);
  android.util.DisplayMetrics metrics=new android.util.DisplayMetrics();
  getWindowManager().getDefaultDisplay().getRealMetrics(metrics);
  int vh=Math.min(light()?324:hud.quality==1?540:720,Math.min(metrics.widthPixels,metrics.heightPixels));
  panel.getHolder().setFixedSize(vh*Math.max(metrics.widthPixels,metrics.heightPixels)/Math.min(metrics.widthPixels,metrics.heightPixels),vh);
 }
 @Override public void onBackPressed(){hud.back();}
 public void surfaceCreated(SurfaceHolder h){chain=engine.createSwapChain(h.getSurface());}
 public void surfaceChanged(SurfaceHolder h,int fmt,int w,int height){
  view.setViewport(new Viewport(0,0,w,height));camera.setProjection(58,(double)w/height,.08,225,Camera.Fov.VERTICAL);
  width=w;this.height=height;
 }
 public void surfaceDestroyed(SurfaceHolder h){if(chain!=null){engine.destroySwapChain(chain);engine.flushAndWait();chain=null;}}
 protected void onResume(){super.onResume();if(replay!=null)replay.onResume();lastTime=due=sample=0;submits=frames=0;Choreographer.getInstance().postFrameCallback(this);}
 protected void onPause(){if(replay!=null)replay.onPause();else if(hud!=null)hud.pause();Choreographer.getInstance().removeFrameCallback(this);super.onPause();}
 public void doFrame(long now){
  Choreographer.getInstance().postFrameCallback(this);
  if(replay!=null){
   if(now+500000L>=due){due=(due==0||now-due>33333333L?now:due)+33333333L;replay.requestRender();hud.invalidate();}
   return;
  }
  if(chain==null||height==0)return;
  long t0=System.nanoTime(),cpu=profile?android.os.Debug.threadCpuTimeNanos():0;
  long delta=now-lastTime;
  // Paused overlays do not need to drive a 3D frame every display tick.
  if(ready&&frames>8&&hud.page!=Hud.PLAY&&hud.page!=Hud.LOAD&&hud.page!=Hud.CAMP
    &&delta<125000000L)return;
  long interval=1000000000L/hud.cap;
  if(now+500000L<due)return;
  due=(due==0||now-due>interval?now:due)+interval;
  float dt=lastTime==0?.033f:Math.min(.09f,delta*1e-9f);lastTime=now;
  if(!lab&&hud.page==Hud.PLAY){
   game.accum+=dt;
   while(game.accum>=1f/60){game.tick(1f/60);game.accum-=1f/60;}
   if(game.over())hud.result();
  }
  long t1=System.nanoTime();
  ready=stage.districts.stream(game.hero.x,game.hero.z);
  long t2=System.nanoTime();
  if(hud.page==Hud.LOAD&&ready){hud.enter(Hud.PLAY);if(lab)Log.i("Dhara","PASS 0");}
  boolean camp=hud.page==Hud.CAMP||hud.page==Hud.SETTINGS;
  stage.draw(game,dt,hud.style,camp,ready);
  camera.setProjection(camp?43:58-22*stage.zoom,(double)width/height,.09,light()?78:106,Camera.Fov.VERTICAL);
  if(hud.page!=Hud.CAMP||frames<9)hud.invalidate();
  long t3=System.nanoTime();
  if(renderer.beginFrame(chain,now)){
   renderer.render(view);renderer.endFrame();
   if(profile){
    long t4=System.nanoTime();
    Log.i("Dhara","PERF "+hud.page+" "+delta/1000+" "+(t1-t0)/1000+" "+(t2-t1)/1000+" "+(t3-t2)/1000+" "+(t4-t3)/1000+" "+(android.os.Debug.threadCpuTimeNanos()-cpu)/1000+" "+scene.getRenderableCount()+" "+pool.size()+" "+ready);
   }
   if(sample==0)sample=now;
   else submits++;
   if(now-sample>=1000000000L){
    hud.fps=Math.round(submits*1e9f/(now-sample));sample=now;submits=0;
    if(hud.page==Hud.PLAY)Log.i("Dhara","SUBMISSIONS_PER_SEC "+hud.fps);
   }
   if(++frames==8){Log.i("Dhara","FRAME_OK "+engine.getBackend());}
  }
 }
 protected void onDestroy(){
  if(replay!=null){super.onDestroy();return;}
  surfaceDestroyed(null);
  io.shutdownNow();
  if(incoming!=null){terrain.asyncCancelLoad();loader.destroyAsset(incoming);}
  terrain.destroy();
  for(String key:new ArrayList<>(pool.keySet()))drop(key);
  scene.removeEntity(sun);engine.destroyEntity(sun);EntityManager.get().destroy(sun);
  scene.setIndirectLight(null);engine.destroyIndirectLight(ambient);
  resources.destroy();loader.destroy();materials.destroyMaterials();materials.destroy();
  engine.destroyView(view);engine.destroyRenderer(renderer);engine.destroyScene(scene);engine.destroySkybox(sky);engine.destroyTexture(skyTexture);
  engine.destroyCameraComponent(cam);EntityManager.get().destroy(cam);engine.destroy();super.onDestroy();
 }
}
