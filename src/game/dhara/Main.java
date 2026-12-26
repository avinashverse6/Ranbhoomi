package game.dhara;
import android.app.Activity;
import android.os.Bundle;
import android.view.*;
import android.util.Log;
import com.google.android.filament.*;
import com.google.android.filament.gltfio.*;
public final class Main extends Activity implements SurfaceHolder.Callback,Choreographer.FrameCallback {
 Engine engine;Renderer renderer;Camera camera;Scene scene;SwapChain chain;
 com.google.android.filament.View view;
 AssetLoader loader;ResourceLoader resources;UbershaderProvider materials;
 int cam,frames;Skybox sky;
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
  SurfaceView panel=new SurfaceView(this);panel.getHolder().addCallback(this);setContentView(panel);
 }
 public void surfaceCreated(SurfaceHolder h){chain=engine.createSwapChain(h.getSurface());}
 public void surfaceChanged(SurfaceHolder h,int fmt,int w,int height){
  view.setViewport(new Viewport(0,0,w,height));camera.setProjection(58,(double)w/height,.08,225,Camera.Fov.VERTICAL);
  camera.lookAt(0,2,4,0,1,0,0,1,0);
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
  surfaceDestroyed(null);resources.destroy();loader.destroy();materials.destroyMaterials();materials.destroy();
  engine.destroyView(view);engine.destroyRenderer(renderer);engine.destroyScene(scene);engine.destroySkybox(sky);
  engine.destroyCameraComponent(cam);EntityManager.get().destroy(cam);engine.destroy();super.onDestroy();
 }
}
