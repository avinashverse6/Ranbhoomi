package game.dhara;
import android.opengl.*;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.util.Log;
import static android.opengl.GLES30.*;
import java.util.*;
import java.util.concurrent.*;
import java.nio.*;
import javax.microedition.khronos.egl.EGLConfig;
import javax.microedition.khronos.opengles.GL10;

final class Stage implements GLSurfaceView.Renderer {
 final Main app; final Rig.Motion motion;
 volatile Match ready; volatile int fps;volatile boolean restarted=true;
 volatile long simMicros;
 final ArrayBlockingQueue<Rig> spare=new ArrayBlockingQueue<>(3);
 final java.util.concurrent.atomic.AtomicReference<Rig> next=new java.util.concurrent.atomic.AtomicReference<>();
 Rig current;
 Stage(Main main){app=main;motion=new Rig.Motion(main);for(int i=0;i<3;i++)spare.add(new Rig());}
 void submit(Match g,Hud h,long now){
  Rig f=spare.poll();if(f==null)return;
  motion.capture(f,g,h,now);Rig old=next.getAndSet(f);if(old!=null)spare.offer(old);
 }
 final ExecutorService io=Executors.newSingleThreadExecutor();
 void stop(){io.shutdownNow();}
 int shader(int type,String src){
  int id=glCreateShader(type);glShaderSource(id,"#version 300 es\n"+src);glCompileShader(id);
  int[] ok=new int[1];glGetShaderiv(id,GL_COMPILE_STATUS,ok,0);
  if(ok[0]==0)throw new IllegalStateException(glGetShaderInfoLog(id));return id;
 }
 static final String ATTR="layout(location=0) in vec3 pos; layout(location=1) in vec2 uv;layout(location=2) in vec4 tint;layout(location=3) in vec3 normal;uniform mat4 vp,model; out vec2 st;out vec4 color;out float fog;out vec3 world;out float slope;";
 static final String SKIN="layout(location=4) in vec4 ids;layout(location=5) in vec4 weights;layout(std140) uniform Palette{vec4 rows[240];};";
 static final String VS="vec4 w=model*vec4(p,1.);world=w.xyz;vec3 N=normalize(mat3(model)*n);slope=N.y;float a=.81+.32*max(0.,dot(N,vec3(-.55,.76,-.35)))+.09*N.y;color=vec4(tint.rgb*a,tint.a);gl_Position=vp*w;st=uv;fog=smoothstep(29.,92.,gl_Position.w);}";
 static final String BONE="mat3x4 b=mat3x4(0.);for(int i=0;i<4;i++){int j=int(ids[i])*3;b+=weights[i]*mat3x4(rows[j],rows[j+1],rows[j+2]);}vec3 p=vec4(pos,1.)*b;vec3 n=vec4(normal,0.)*b;";
 static final String FS="precision highp float;in vec2 st;in vec4 color;in float fog;in vec3 world;in float slope;uniform sampler2D tex;uniform int kind;uniform vec3 dye;out vec4 result;";
 static final String SURFACE="void main(){vec4 a=texture(tex,st);if(kind==1&&a.a<.34)discard;vec3 c=a.rgb*color.rgb*dye;result=vec4(mix(c,vec3(.72,.79,.85),fog),a.a*color.a);}";
 static final String LAND="uniform sampler2D grass,soil,track,stone,shore;void main(){vec3 m=texture(tex,st).rgb;vec2 p=world.xz;vec2 dx=dFdx(p),dy=dFdy(p);vec3 c=mix(texture(grass,p*.21).rgb*vec3(.80,.96,.53),texture(soil,p*.17).rgb*vec3(.99,.77,.52),m.g);if(slope<.98)c=mix(c,textureGrad(stone,p*.13,dx*.13,dy*.13).rgb*.86,smoothstep(.02,.18,1.-slope));if(world.y<2.1)c=mix(c,textureGrad(shore,p*.22,dx*.22,dy*.22).rgb,1.-smoothstep(.1,2.1,world.y));if(m.r>.001)c=mix(c,textureGrad(track,p*.20,dx*.20,dy*.20).rgb*vec3(1.19,.94,.68),m.r);result=vec4(mix(c*color.rgb*m.b*1.22,vec3(.72,.79,.85),fog),1.);}";
 final class Program{
  int id,matrix,projection,kind,dye;
  Program(boolean skin,boolean land){
   id=glCreateProgram();
   glAttachShader(id,shader(GL_VERTEX_SHADER,ATTR+(skin?SKIN:"")+"void main(){"+(skin?BONE:"vec3 p=pos,n=normal;")+VS));
   glAttachShader(id,shader(GL_FRAGMENT_SHADER,FS+(land?LAND:SURFACE)));
   glLinkProgram(id);int[] ok=new int[1];glGetProgramiv(id,GL_LINK_STATUS,ok,0);
   if(ok[0]==0)throw new IllegalStateException(glGetProgramInfoLog(id));
   glUseProgram(id);matrix=loc("model");projection=loc("vp");kind=loc("kind");dye=loc("dye");
   if(skin)glUniformBlockBinding(id,glGetUniformBlockIndex(id,"Palette"),0);
   String[] samplers={"tex","grass","soil","track","stone","shore"};
   for(int i=0;i<samplers.length;i++)glUniform1i(loc(samplers[i]),i);
  }
  int loc(String n){return glGetUniformLocation(id,n);}
 }
 Program basic,actor,land,active;
 int sky,skyView,skyTexture;
 void initSky(){
  sky=glCreateProgram();
  glAttachShader(sky,shader(GL_VERTEX_SHADER,"uniform mat4 inv;out vec3 ray;void main(){vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);ray=(inv*vec4(p,1.,1.)).xyz;gl_Position=vec4(p,1.,1.);}"));
  glAttachShader(sky,shader(GL_FRAGMENT_SHADER,"precision mediump float;in highp vec3 ray;uniform samplerCube panorama;out vec4 result;void main(){vec3 c=texture(panorama,ray).rgb;result=vec4(mix(vec3(.72,.79,.85),c,smoothstep(0.,.23,normalize(ray).y)),1.);}"));
  glLinkProgram(sky);int[] id=new int[1];glGetProgramiv(sky,GL_LINK_STATUS,id,0);
  if(id[0]==0)throw new IllegalStateException(glGetProgramInfoLog(sky));
  skyView=glGetUniformLocation(sky,"inv");
  glGenTextures(1,id,0);skyTexture=id[0];glBindTexture(GL_TEXTURE_CUBE_MAP,skyTexture);
  glTexParameteri(GL_TEXTURE_CUBE_MAP,GL_TEXTURE_MIN_FILTER,GL_LINEAR);
 }
 void sky(Rig f){
  System.arraycopy(f.view,0,model,0,16);model[12]=model[13]=model[14]=0;
  Matrix.multiplyMM(vp,0,projection,0,model,0);Matrix.invertM(model,0,vp,0);
  glUseProgram(sky);glUniformMatrix4fv(skyView,1,false,model,0);
  glDisable(GL_DEPTH_TEST);glDrawArrays(GL_TRIANGLES,0,3);glEnable(GL_DEPTH_TEST);draws++;triangles++;
 }
 static final String[] scans={"grass_ground","brown_mud_03","grass_path_2","rocky_terrain_02","ganges_river_pebbles"};
 static final class Clip {int frames;float[] keys;}
 static final class Image {Bitmap bitmap;int id,refs;}
 static final class Part {int kind,flag,count,vbo,ibo;String texture;ByteBuffer vertices,indices;}
 static final class Mesh {
  String name;int bones;Part[] parts;final HashMap<String,Clip> clips=new HashMap<>();
  final HashMap<String,Bitmap> images=new HashMap<>();
 }
 final Map<String,Image> images=new HashMap<>();
 final Map<String,Mesh> meshes=new HashMap<>();
 final Set<String> loading=new HashSet<>();
 final ArrayBlockingQueue<Mesh> queued=new ArrayBlockingQueue<>(3);
 final Set<String> known=ConcurrentHashMap.newKeySet();
 volatile int generation;volatile RuntimeException failure;
 static String string(ByteBuffer b){byte[] a=new byte[b.getInt()];b.get(a);return new String(a,java.nio.charset.StandardCharsets.US_ASCII);}
 static ByteBuffer chunk(ByteBuffer b,int n){ByteBuffer out=ByteBuffer.allocateDirect(n).order(ByteOrder.nativeOrder());out.put(b.array(),b.position(),n);out.flip();b.position(b.position()+n);return out;}
 Bitmap bitmap(String n){
  byte[] raw=app.bytes(n);Bitmap b=BitmapFactory.decodeByteArray(raw,0,raw.length);
  if(b==null)throw new IllegalStateException(n);return b;
 }
 Mesh read(String n){
  Mesh m=new Mesh();m.name=n;
  if(n.equals("ground")){
   for(int i=0;i<6;i++)m.images.put("sky"+i,bitmap("sky"+i));
   for(String key:scans)m.images.put(key,bitmap(key));m.parts=new Part[0];return m;
  }
  ByteBuffer b=ByteBuffer.wrap(app.bytes(n+".mesh")).order(ByteOrder.LITTLE_ENDIAN);
  m.bones=b.getInt();int clips=b.getInt();m.parts=new Part[b.getInt()];
  for(int i=0;i<clips;i++){
   String key=string(b).replace(n+"_","");Clip c=new Clip();c.frames=b.getInt();c.keys=new float[c.frames*m.bones*12];
   b.asFloatBuffer().get(c.keys);b.position(b.position()+c.keys.length*4);m.clips.put(key,c);
  }
  for(int i=0;i<m.parts.length;i++){
   Part p=m.parts[i]=new Part();p.kind=b.getInt();p.flag=b.getInt();int size=b.getInt();p.count=b.getInt();p.texture=string(b);
   p.vertices=chunk(b,size*(m.bones>0?80:48));p.indices=chunk(b,p.count*4);
   if(p.kind==2||!known.contains(p.texture)&&!m.images.containsKey(p.texture))m.images.put(p.texture,bitmap(p.texture));
  }
  if(b.hasRemaining())throw new IllegalStateException(n);return m;
 }
 Mesh want(String name){
  Mesh m=meshes.get(name);if(m!=null)return m;
  if(loading.size()<10&&loading.add(name)){
   int token=generation;
   io.execute(()->{
    try{if(token!=generation)return;Mesh value=read(name);
     if(token==generation)queued.put(value);
    }catch(InterruptedException ignored){Thread.currentThread().interrupt();}
    catch(RuntimeException e){failure=e;}
   });
  }
  return null;
 }
 int buffer(int type,ByteBuffer data){
  int[] id=new int[1];glGenBuffers(1,id,0);glBindBuffer(type,id[0]);glBufferData(type,data.remaining(),data,GL_STATIC_DRAW);return id[0];
 }
 int palette;
 void upload(Mesh m){
  for(Map.Entry<String,Bitmap> e:m.images.entrySet()){
   Bitmap b=e.getValue();
   if(e.getKey().startsWith("sky")){
    GLUtils.texImage2D(GL_TEXTURE_CUBE_MAP_POSITIVE_X+e.getKey().charAt(3)-48,0,b,0);
   }else if(!images.containsKey(e.getKey())){
    int[] id=new int[1];glGenTextures(1,id,0);glBindTexture(GL_TEXTURE_2D,id[0]);
    GLUtils.texImage2D(GL_TEXTURE_2D,0,b,0);glGenerateMipmap(GL_TEXTURE_2D);
    Image t=new Image();t.id=id[0];images.put(e.getKey(),t);known.add(e.getKey());
   }
   b.recycle();
  }
  m.images.clear();
  for(Part p:m.parts){
   p.vbo=buffer(GL_ARRAY_BUFFER,p.vertices);p.ibo=buffer(GL_ELEMENT_ARRAY_BUFFER,p.indices);p.vertices=p.indices=null;
   Image t=images.get(p.texture);t.refs++;
   if(p.kind==2){
    glBindTexture(GL_TEXTURE_2D,t.id);
    glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_WRAP_S,GL_CLAMP_TO_EDGE);glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_WRAP_T,GL_CLAMP_TO_EDGE);
   }
  }
  meshes.put(m.name,m);loading.remove(m.name);
 }
 void drop(Mesh m){
  for(Part p:m.parts){
   glDeleteBuffers(2,new int[]{p.vbo,p.ibo},0);Image t=images.get(p.texture);
   if(--t.refs==0&&p.kind==2){
    glDeleteTextures(1,new int[]{t.id},0);images.remove(p.texture);known.remove(p.texture);
   }
  }
 }
 public void onSurfaceCreated(GL10 gl,EGLConfig cfg){
  generation++;known.clear();queued.clear();loading.clear();images.clear();meshes.clear();ready=null;active=null;
  initSky();basic=new Program(false,false);actor=new Program(true,false);land=new Program(false,true);
  int[] id=new int[1];glGenBuffers(1,id,0);palette=id[0];glBindBuffer(GL_UNIFORM_BUFFER,palette);glBufferData(GL_UNIFORM_BUFFER,3840,null,GL_DYNAMIC_DRAW);glBindBufferBase(GL_UNIFORM_BUFFER,0,palette);
  glEnable(GL_DEPTH_TEST);glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA);
  glClearColor(.72f,.79f,.85f,1);
  for(int i=0;i<4;i++)glEnableVertexAttribArray(i);
  Log.i("Dhara","GLES "+glGetString(GL_VERSION));
 }
 float aspect;
 public void onSurfaceChanged(GL10 gl,int w,int h){glViewport(0,0,w,h);aspect=w/(float)h;Log.i("Dhara","VIEW "+w+"x"+h);}
 final FloatBuffer pose=ByteBuffer.allocateDirect(3840).order(ByteOrder.nativeOrder()).asFloatBuffer();
 final float[] model=new float[16],projection=new float[16],vp=new float[16];
 final float[][] previous=new float[80][960];
 final String[] lastClip=new String[80];final float[] fade=new float[80];
 int draws,triangles;float dt;
 void animate(Mesh m,Rig.Draw d){
  Clip c=m.clips.get(d.clip);if(c==null)throw new IllegalStateException(m.name+" "+d.clip);
  float t=(d.phase-(float)Math.floor(d.phase))*(c.frames-1);int stride=m.bones*12;
  int a=Math.min((int)t,c.frames-2);float u=t-a;int start=a*stride;
  pose.clear();float mix=1;
  if(d.index>=0){
   if(lastClip[d.index]!=d.clip){fade[d.index]=lastClip[d.index]==null?1:0;lastClip[d.index]=d.clip;}
   mix=fade[d.index]=Math.min(1,fade[d.index]+dt*10);
  }
  for(int i=0;i<stride;i++){
   float v=c.keys[start+i]*(1-u)+c.keys[start+i+stride]*u;
   if(d.index>=0){float[] old=previous[d.index];v=old[i]=v*mix+old[i]*(1-mix);}
   pose.put(v);
  }
  pose.flip();glBindBuffer(GL_UNIFORM_BUFFER,palette);glBufferSubData(GL_UNIFORM_BUFFER,0,stride*4,pose);
 }
 void draw(Mesh m,Rig.Draw d,boolean foliage){
  Matrix.setIdentityM(model,0);
  if(d!=null){
   Matrix.translateM(model,0,d.x,d.y,-d.z);Matrix.rotateM(model,0,-d.yaw*57.29578f,0,1,0);Matrix.scaleM(model,0,d.scale,d.scale,d.scale);
   if(m.bones!=0)animate(m,d);
  }
  for(Part p:m.parts){
   if(d==null&&foliage!=(p.kind==1))continue;
   if(p.flag!=0&&(p.flag==5?!d.clip.equals("BowDraw"):d.item!=p.flag-1))continue;
   Program use=m.bones>0?actor:p.kind==2?land:basic;
   if(use!=active){
    glUseProgram(use.id);active=use;glUniformMatrix4fv(use.projection,1,false,vp,0);
    if(use==actor){glEnableVertexAttribArray(4);glEnableVertexAttribArray(5);}
    else{glDisableVertexAttribArray(4);glDisableVertexAttribArray(5);}
   }
   glUniformMatrix4fv(use.matrix,1,false,model,0);glUniform1i(use.kind,p.kind);
   int style=d!=null&&d.index==0?current.style:0;
   glUniform3f(use.dye,style==2?1.12f:1,style==2?.91f:1,style==1?1.16f:1);
   glBindTexture(GL_TEXTURE_2D,images.get(p.texture).id);
   glBindBuffer(GL_ARRAY_BUFFER,p.vbo);glBindBuffer(GL_ELEMENT_ARRAY_BUFFER,p.ibo);
   int stride=m.bones==0?48:80;
   glVertexAttribPointer(0,3,GL_FLOAT,false,stride,0);glVertexAttribPointer(1,2,GL_FLOAT,false,stride,12);
   glVertexAttribPointer(2,4,GL_FLOAT,false,stride,20);glVertexAttribPointer(3,3,GL_FLOAT,false,stride,36);
   if(m.bones>0){glVertexAttribPointer(4,4,GL_FLOAT,false,stride,48);glVertexAttribPointer(5,4,GL_FLOAT,false,stride,64);}
   if(p.kind==3){glEnable(GL_BLEND);glDepthMask(false);}
   glDrawElements(GL_TRIANGLES,p.count,GL_UNSIGNED_INT,0);draws++;triangles+=p.count/3;
   if(p.kind==3){glDepthMask(true);glDisable(GL_BLEND);}
  }
 }
 long stamp,prev,peak;int frames,warm;
 final Mesh[] region=new Mesh[9];
 public void onDrawFrame(GL10 unused){
  glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT);
  if(failure!=null)throw failure;
  Rig f=next.getAndSet(null);
  if(f!=null){if(current!=null)spare.offer(current);current=f;}
  if(current==null)return;
  f=current;
  if(restarted){warm=frames=0;stamp=0;restarted=false;}
  long start=System.nanoTime();dt=Math.min(.15f,(start-prev)*1e-9f);prev=start;
  draws=triangles=0;active=null;
  for(int i=0;i<2;i++){
   Mesh m=queued.poll();if(m==null)break;upload(m);
   if(System.nanoTime()-start>2000000L)break;
  }
  peak=Math.max(peak,System.nanoTime()-start);
  int x=f.tile%20,z=f.tile/20;
  for(Iterator<Mesh> it=meshes.values().iterator();it.hasNext();){
   Mesh m=it.next();if(!Character.isDigit(m.name.charAt(0)))continue;
   int id=Integer.parseInt(m.name);
   if(Math.abs(id%20-x)>1||Math.abs(id/20-z)>1){drop(m);it.remove();}
  }
  boolean ok=want("ground")!=null;
  ok&=want(Integer.toString(f.tile))!=null;
  String body=f.camp||f.quality==2?"courier":"travel";ok&=want(body)!=null;
  int size=0;
  for(int i=Math.max(0,x-1);i<=Math.min(19,x+1);i++)for(int j=Math.max(0,z-1);j<=Math.min(19,z+1);j++){
   Mesh m=want(Integer.toString(i+j*20));if(m!=null)region[size++]=m;else ok=false;
  }
  for(int i=0;i<f.count;i++)if(want(f.list[i].name)==null&&f.list[i].clip!=null)ok=false;
  if(!meshes.containsKey("ground"))return;
  for(int i=0;i<scans.length;i++){glActiveTexture(GL_TEXTURE1+i);glBindTexture(GL_TEXTURE_2D,images.get(scans[i]).id);}
  glActiveTexture(GL_TEXTURE0);
  Matrix.perspectiveM(projection,0,f.fov,aspect,.09f,96);
  sky(f);
  Matrix.multiplyMM(vp,0,projection,0,f.view,0);
  for(int i=0;i<size;i++)draw(region[i],null,false);
  for(int i=0;i<f.count;i++){
   Rig.Draw d=f.list[i];Mesh m=meshes.get(d.name);
   if(m!=null)draw(m,d,false);
  }
  for(int i=0;i<size;i++)draw(region[i],null,true);
  if(ok){
   ready=f.source;
   if(++warm==4){
    int err=glGetError();if(err!=GL_NO_ERROR)throw new IllegalStateException("GL "+err);
    Log.i("Dhara","FRAME_OK GLES3");
   }
  }
  if(stamp==0)stamp=start;
  else if(++frames>0&&start-stamp>=1000000000L){
   fps=Math.round(frames*1e9f/(start-stamp));
   if(app.profile)Log.i("Dhara","SAMPLE drawHz="+fps+" batches="+draws+" tris="+triangles+" peakUploadUs="+peak/1000+" simulationUs="+simMicros+" textures="+images.size());
   frames=0;stamp=start;peak=0;simMicros=0;
  }
 }
}
