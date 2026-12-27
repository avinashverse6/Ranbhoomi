package game.dhara;

import android.opengl.*;
import android.graphics.*;
import android.util.Log;
import java.nio.*;
import static android.opengl.GLES30.*;
import javax.microedition.khronos.egl.EGLConfig;
import javax.microedition.khronos.opengles.GL10;

/** x86 lab only. Same world coordinates, source textures and camera. No game replacement. */
final class Replay extends GLSurfaceView implements GLSurfaceView.Renderer {
 final Main app;
 int program,pass,location,flags;
 int[] textures;
 Batch[] batches;
 final float[] vp=new float[16];
 static final class Batch { int alpha,terrain,texture,vbo,ibo,count; }
 Replay(Main a){
  super(a);app=a;setEGLContextClientVersion(3);
  setEGLConfigChooser(8,8,8,8,24,0);
  getHolder().setFixedSize(576,324);
  setRenderer(this);setRenderMode(RENDERMODE_WHEN_DIRTY);
 }
 int shader(int type,String src){
  int id=glCreateShader(type);glShaderSource(id,"#version 300 es\n"+src);glCompileShader(id);
  int[] ok=new int[1];glGetShaderiv(id,GL_COMPILE_STATUS,ok,0);
  if(ok[0]==0)throw new IllegalStateException(glGetShaderInfoLog(id));return id;
 }
 int upload(int target,ByteBuffer b,int bytes){
  int[] key=new int[1];glGenBuffers(1,key,0);glBindBuffer(target,key[0]);
  glBufferData(target,bytes,b.slice(),GL_STATIC_DRAW);b.position(b.position()+bytes);return key[0];
 }
 public void onSurfaceCreated(GL10 gl,EGLConfig config){
  Log.i("Dhara","REPLAY "+glGetString(GL_RENDERER));
  program=glCreateProgram();
  glAttachShader(program,shader(GL_VERTEX_SHADER,
   "layout(location=0) in vec3 pos; layout(location=1) in vec2 uv; layout(location=2) in vec3 tint; layout(location=3) in vec3 normal; uniform mat4 vp; out vec2 st; out vec3 rgb; out float fog; void main(){gl_Position=vp*vec4(pos,1.);st=uv;rgb=tint*(.75+.25*max(dot(normal,vec3(-.55,.76,-.35)),0.));fog=smoothstep(30.,86.,gl_Position.w);}"));
  glAttachShader(program,shader(GL_FRAGMENT_SHADER,
   "precision mediump float; in vec2 st; in vec3 rgb; in float fog; uniform sampler2D tex; uniform ivec2 flags; out vec4 result; void main(){vec4 c=flags.y==1?vec4(1.):texture(tex,st);if(flags.x==1 && c.a<.33)discard;result=vec4(mix(rgb*c.rgb,vec3(.68,.77,.84),fog),1.);}"));
  glLinkProgram(program);int[] ok=new int[1];glGetProgramiv(program,GL_LINK_STATUS,ok,0);
  if(ok[0]==0)throw new IllegalStateException(glGetProgramInfoLog(program));
  glUseProgram(program);location=glGetUniformLocation(program,"vp");flags=glGetUniformLocation(program,"flags");
  ByteBuffer b=app.buffer("replay").order(ByteOrder.LITTLE_ENDIAN);
  textures=new int[b.getInt()];batches=new Batch[b.getInt()];b.getInt();
  glGenTextures(textures.length,textures,0);
  for(int id:textures){
   byte[] data=new byte[b.getInt()];b.get(data);
   Bitmap image=BitmapFactory.decodeByteArray(data,0,data.length);
   glBindTexture(GL_TEXTURE_2D,id);GLUtils.texImage2D(GL_TEXTURE_2D,0,image,0);
   glGenerateMipmap(GL_TEXTURE_2D);image.recycle();
  }
  for(int j=0;j<batches.length;j++){
   Batch a=batches[j]=new Batch();a.alpha=b.getInt();a.terrain=b.getInt();a.texture=textures[b.getInt()];
   int verts=b.getInt();a.count=b.getInt();a.vbo=upload(GL_ARRAY_BUFFER,b,verts*44);a.ibo=upload(GL_ELEMENT_ARRAY_BUFFER,b,a.count*4);
  }
  if(b.hasRemaining()||glGetError()!=GL_NO_ERROR)throw new IllegalStateException("replay upload");
  glEnable(GL_DEPTH_TEST);glClearColor(.68f,.77f,.84f,1);
  for(int i=0;i<4;i++)glEnableVertexAttribArray(i);
 }
 public void onSurfaceChanged(GL10 gl,int w,int h){
  glViewport(0,0,w,h);float[] p=new float[16],v=new float[16];
  Match g=app.game;float x=g.hero.x-.46f,z=-g.hero.z-3.85f*Match.cosf(g.pitch),y=g.b.floor(g.hero.x,g.hero.z)+1.4f+3.85f*Match.sinf(g.pitch);
  android.opengl.Matrix.perspectiveM(p,0,58,(float)w/h,.09f,78);
  android.opengl.Matrix.setLookAtM(v,0,x,y,z,x,y-(float)Math.tan(g.pitch),z+1,0,1,0);
  android.opengl.Matrix.multiplyMM(vp,0,p,0,v,0);
  Log.i("Dhara","GL_VIEW "+w+"x"+h);
 }
 int last=-1;
 public void onDrawFrame(GL10 gl){
  int mode=app.probeMode;
  glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT);glUseProgram(program);glUniformMatrix4fv(location,1,false,vp,0);
  int tris=0,draws=0;
  for(Batch a:batches){
   if(mode==1&&a.alpha==1||mode==2&&a.terrain==0||mode==4)continue;
   glBindBuffer(GL_ARRAY_BUFFER,a.vbo);glBindBuffer(GL_ELEMENT_ARRAY_BUFFER,a.ibo);
   glVertexAttribPointer(0,3,GL_FLOAT,false,44,0);glVertexAttribPointer(1,2,GL_FLOAT,false,44,12);
   glVertexAttribPointer(2,3,GL_FLOAT,false,44,20);glVertexAttribPointer(3,3,GL_FLOAT,false,44,32);
   glBindTexture(GL_TEXTURE_2D,a.texture);glUniform2i(flags,a.alpha,mode==3?1:0);
   glDrawElements(GL_TRIANGLES,a.count,GL_UNSIGNED_INT,0);draws++;tris+=a.count/3;
  }
  if(last!=mode){
   if(glGetError()!=GL_NO_ERROR)throw new IllegalStateException("replay draw");
   last=mode;Log.i("Dhara","PASS "+mode+" draws "+draws+" tris "+tris);
  }
 }
}
