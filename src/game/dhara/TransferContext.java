package game.dhara;

import android.opengl.*;
import static android.opengl.EGL14.*;

/** Single loader, one private drawing surface. Never terminate the view's display. */
final class TransferContext {
 private final EGLDisplay display;
 private final EGLContext parent;
 private EGLContext child=EGL_NO_CONTEXT;
 private EGLSurface surface=EGL_NO_SURFACE;
 private boolean disabled;
 TransferContext(){
  display=eglGetCurrentDisplay();
  parent=eglGetCurrentContext();
 }
 boolean bind(){
  if(disabled)return false;
  if(!child.equals(EGL_NO_CONTEXT))return true;
  int[] n=new int[1];
  EGLConfig[] config=new EGLConfig[1];
  if(!eglQueryContext(display,parent,EGL_CONFIG_ID,n,0)||
     !eglChooseConfig(display,new int[]{EGL_CONFIG_ID,n[0],EGL_NONE},0,config,0,1,n,0)||n[0]!=1)return fallback();
  child=eglCreateContext(display,config[0],parent,new int[]{EGL_CONTEXT_CLIENT_VERSION,3,EGL_NONE},0);
  if(child.equals(EGL_NO_CONTEXT))return fallback();
  surface=eglCreatePbufferSurface(display,config[0],new int[]{EGL_WIDTH,1,EGL_HEIGHT,1,EGL_NONE},0);
  if(surface.equals(EGL_NO_SURFACE)||!eglMakeCurrent(display,surface,surface,child))return fallback();
  android.util.Log.i("Dhara","SHARED_UPLOAD ready");
  return true;
 }
 private boolean fallback(){
  android.util.Log.i("Dhara","SHARED_UPLOAD fallback "+eglGetError());
  close();return false;
 }
 void close(){
  disabled=true;
  if(!child.equals(EGL_NO_CONTEXT)){
   eglMakeCurrent(display,EGL_NO_SURFACE,EGL_NO_SURFACE,EGL_NO_CONTEXT);
   if(!surface.equals(EGL_NO_SURFACE))eglDestroySurface(display,surface);
   eglDestroyContext(display,child);child=EGL_NO_CONTEXT;
  }
 }
}
