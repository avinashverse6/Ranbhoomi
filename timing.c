// Optional, GL-thread only. A callback is never substituted for a display time.
#include <jni.h>
#include <EGL/egl.h>
#include <EGL/eglext.h>
#include <string.h>
JNIEXPORT jlong JNICALL Java_game_dhara_Trial_stamp(JNIEnv* e,jclass c,jlong op){
 EGLDisplay d=eglGetCurrentDisplay(); EGLSurface s=eglGetCurrentSurface(EGL_DRAW);
 if(!d||!s)return -1;
 if(op==-3)return eglSurfaceAttrib(d,s,EGL_TIMESTAMPS_ANDROID,EGL_FALSE);
 if(op==-2){
  const char* ex=eglQueryString(d,EGL_EXTENSIONS);
  if(!ex||!strstr(ex,"EGL_ANDROID_get_frame_timestamps"))return 0;
  PFNEGLGETFRAMETIMESTAMPSUPPORTEDANDROIDPROC supported=(PFNEGLGETFRAMETIMESTAMPSUPPORTEDANDROIDPROC)eglGetProcAddress("eglGetFrameTimestampSupportedANDROID");
  return supported&&supported(d,s,EGL_DISPLAY_PRESENT_TIME_ANDROID)&&eglSurfaceAttrib(d,s,EGL_TIMESTAMPS_ANDROID,EGL_TRUE);
 }
 if(op==-1){
  EGLuint64KHR id=0;
  PFNEGLGETNEXTFRAMEIDANDROIDPROC next=(PFNEGLGETNEXTFRAMEIDANDROIDPROC)eglGetProcAddress("eglGetNextFrameIdANDROID");
  return next&&next(d,s,&id)?(jlong)id:-1;
 }
 PFNEGLGETFRAMETIMESTAMPSANDROIDPROC readTimes=(PFNEGLGETFRAMETIMESTAMPSANDROIDPROC)eglGetProcAddress("eglGetFrameTimestampsANDROID");
 EGLint key=EGL_DISPLAY_PRESENT_TIME_ANDROID;EGLnsecsANDROID time=0;
 return readTimes&&readTimes(d,s,op,1,&key,&time)&&time>0?time:0;
}
