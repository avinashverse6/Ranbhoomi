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
 Engine engine;Renderer renderer;Camera camera;Scene scene;SwapChain chain;
 com.google.android.filament.View view;
 AssetLoader loader;ResourceLoader resources;UbershaderProvider materials;
 int cam,frames,sun;Skybox sky;IndirectLight ambient;
 final Map<String,FilamentAsset> pool=new HashMap<>();
 FilamentAsset load(String name){
  try(InputStream in=getAssets().open(name+".glb")){
   byte[] raw=new byte[in.available()];new DataInputStream(in).readFully(raw);
   ByteBuffer data=ByteBuffer.allocateDirect(raw.length);data.put(raw);data.flip();
   FilamentAsset asset=loader.createAsset(data);
   if(asset==null)throw new IllegalStateException("Asset "+name);
   resources.loadResources(asset);asset.releaseSourceData();pool.put(name,asset);
   scene.addEntities(asset.getEntities());return asset;
  }catch(IOException e){throw new IllegalStateException(e);}
 }
 void drop(String name){
  FilamentAsset asset=pool.remove(name);scene.removeEntities(asset.getEntities());loader.destroyAsset(asset);
 }
 void place(int id,float x,float y,float z,float yaw){
  float[] m=new float[16];android.opengl.Matrix.setIdentityM(m,0);
  android.opengl.Matrix.translateM(m,0,x,y,-z);android.opengl.Matrix.rotateM(m,0,180-yaw,0,1,0);
  TransformManager tm=engine.getTransformManager();tm.setTransform(tm.getInstance(id),m);
 }
 protected void onCreate(Bundle state){
  super.onCreate(state);
  Gltfio.init();
  engine=Engine.create(Engine.Backend.OPENGL);
  renderer=engine.createRenderer();scene=engine.createScene();view=engine.createView();
  cam=EntityManager.get().create();camera=engine.createCamera(cam);
  view.setCamera(camera);view.setScene(scene);view.setPostProcessingEnabled(false);
  sky=new Skybox.Builder().color(.19f,.48f,.73f,1).build(engine);scene.setSkybox(sky);
  materials=new UbershaderProvider(engine);
  loader=new AssetLoader(engine,materials,EntityManager.get());resources=new ResourceLoader(engine);
  ambient=new IndirectLight.Builder().irradiance(1,new float[]{.84f,.88f,1}).intensity(28500).build(engine);scene.setIndirectLight(ambient);
  sun=EntityManager.get().create();
  new LightManager.Builder(LightManager.Type.SUN).direction(.46f,-.78f,-.38f).color(1,.91f,.76f).intensity(74000).build(engine,sun);
  scene.addEntity(sun);camera.setExposure(16,1f/125,100);
  load("166");FilamentAsset body=load("Guard");place(body.getRoot(),-350,15,-186,180);
  body.getInstance().getAnimator().updateBoneMatrices();
  SurfaceView panel=new SurfaceView(this);panel.getHolder().addCallback(this);setContentView(panel);
 }
 public void surfaceCreated(SurfaceHolder h){chain=engine.createSwapChain(h.getSurface());}
 public void surfaceChanged(SurfaceHolder h,int fmt,int w,int height){
  view.setViewport(new Viewport(0,0,w,height));camera.setProjection(58,(double)w/height,.08,225,Camera.Fov.VERTICAL);
  camera.lookAt(-350,16.9,189,-350,16,186,0,1,0);
 }
 public void surfaceDestroyed(SurfaceHolder h){if(chain!=null){engine.destroySwapChain(chain);engine.flushAndWait();chain=null;}}
 protected void onResume(){super.onResume();frames=0;Choreographer.getInstance().postFrameCallback(this);}
 protected void onPause(){Choreographer.getInstance().removeFrameCallback(this);super.onPause();}
 public void doFrame(long now){
  Choreographer.getInstance().postFrameCallback(this);
  if(chain!=null && renderer.beginFrame(chain,now)){
   renderer.render(view);renderer.endFrame();
   if(++frames==8){engine.flushAndWait();Log.i("Dhara","FRAME_OK "+engine.getBackend());}
  }
 }
 protected void onDestroy(){
  surfaceDestroyed(null);
  for(String key:new ArrayList<>(pool.keySet()))drop(key);
  scene.removeEntity(sun);engine.destroyEntity(sun);EntityManager.get().destroy(sun);
  scene.setIndirectLight(null);engine.destroyIndirectLight(ambient);
  resources.destroy();loader.destroy();materials.destroyMaterials();materials.destroy();
  engine.destroyView(view);engine.destroyRenderer(renderer);engine.destroyScene(scene);engine.destroySkybox(sky);
  engine.destroyCameraComponent(cam);EntityManager.get().destroy(cam);engine.destroy();super.onDestroy();
 }
}
