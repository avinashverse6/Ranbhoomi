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
 static final String VS="vec4 w=model*vec4(p,1.);world=w.xyz;vec3 N=normalize(mat3(model)*n);slope=N.y;float a=.78+.42*max(0.,dot(N,vec3(-.64,.67,.38)))+.075*N.y;color=vec4(tint.rgb*a,tint.a);gl_Position=vp*w;st=uv;fog=smoothstep(29.,92.,gl_Position.w);}";
 static final String BONE="mat3x4 b=mat3x4(0.);for(int i=0;i<4;i++){if(weights[i]==0.)continue;int j=int(ids[i])*3;b+=weights[i]*mat3x4(rows[j],rows[j+1],rows[j+2]);}vec3 p=vec4(pos,1.)*b;vec3 n=vec4(normal,0.)*b;";
 static final String FS="precision highp float;in vec2 st;in vec4 color;in float fog;in vec3 world;in float slope;uniform sampler2D tex;uniform int kind;uniform vec3 dye;out vec4 result;";
 static final String SURFACE="void main(){vec4 a=texture(tex,st);if(kind==4){result=a;return;}if(kind==1&&a.a<.34)discard;vec3 c=a.rgb*color.rgb*dye;result=vec4(mix(c,vec3(.76,.82,.86),fog),a.a*color.a);}";
 static final String LAND="uniform sampler2D grass,soil,track,stone,shore;uniform int coast;void main(){vec3 m=texture(tex,st).rgb;vec2 p=world.xz;vec3 c=texture(grass,p*.16,-.38).rgb*vec3(.82,.89,.58);if((coast&4)!=0)c=mix(c,texture(soil,p*.17).rgb*vec3(.99,.77,.52),m.g);if((coast&2)!=0)c=mix(c,texture(stone,p*.13).rgb*.86,smoothstep(.02,.18,1.-slope));if((coast&1)!=0)c=mix(c,texture(shore,p*.22).rgb,1.-smoothstep(.1,2.1,world.y));if((coast&8)!=0)c=mix(c,texture(track,p*.20,-.32).rgb*vec3(1.13,.96,.74),m.r);result=vec4(mix(c*color.rgb*m.b*1.13,vec3(.76,.82,.86),fog),1.);}";
 final class Program{
  int id,matrix,projection,kind,dye,coast;
  Program(boolean skin,boolean land){
   id=glCreateProgram();
   glAttachShader(id,shader(GL_VERTEX_SHADER,ATTR+(skin?SKIN:"")+"void main(){"+(skin?BONE:"vec3 p=pos,n=normal;")+VS));
   glAttachShader(id,shader(GL_FRAGMENT_SHADER,FS+(land?LAND:SURFACE)));
   glLinkProgram(id);int[] ok=new int[1];glGetProgramiv(id,GL_LINK_STATUS,ok,0);
   if(ok[0]==0)throw new IllegalStateException(glGetProgramInfoLog(id));
   glUseProgram(id);matrix=loc("model");projection=loc("vp");kind=loc("kind");dye=loc("dye");coast=loc("coast");
   if(skin)glUniformBlockBinding(id,glGetUniformBlockIndex(id,"Palette"),0);
   String[] samplers={"tex","grass","soil","track","stone","shore"};
   for(int i=0;i<samplers.length;i++)glUniform1i(loc(samplers[i]),i);
  }
  int loc(String n){return glGetUniformLocation(id,n);}
 }
 Program basic,actor,land,active;
 static final String[] scans={"grass_ground","brown_mud_03","grass_path_2","rocky_terrain_02","ganges_river_pebbles"};
 static final class Clip {int frames;float[] keys;}
 static final class Image {Bitmap bitmap;int id,refs;}
 static final class Part {int kind,flag,count,vbo,ibo;float[] box=new float[6];String texture;ByteBuffer vertices,indices;}
 static final class Mesh {
  String name;int bones;Part[] parts;final HashMap<String,Clip> clips=new HashMap<>();
  final HashSet<String> masks=new HashSet<>();final HashMap<String,Bitmap> images=new HashMap<>();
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
   for(String key:scans)m.images.put(key,bitmap(key));m.parts=new Part[0];return m;
  }
  ByteBuffer b=ByteBuffer.wrap(app.bytes(n+".mesh")).order(ByteOrder.LITTLE_ENDIAN);
  m.bones=b.getInt();int clips=b.getInt();m.parts=new Part[b.getInt()];
  for(int i=0;i<clips;i++){
   String key=string(b).replace(n+"_","");Clip c=new Clip();c.frames=b.getInt();c.keys=new float[c.frames*m.bones*12];
   b.asFloatBuffer().get(c.keys);b.position(b.position()+c.keys.length*4);m.clips.put(key,c);
  }
  for(int i=0;i<m.parts.length;i++){
   Part p=m.parts[i]=new Part();p.kind=b.getInt();p.flag=b.getInt();int size=b.getInt();p.count=b.getInt();p.texture=string(b);for(int j=0;j<6;j++)p.box[j]=b.getFloat();
   p.vertices=chunk(b,size*(m.bones>0?80:48));p.indices=chunk(b,p.count*4);
   if(p.kind==2)m.masks.add(p.texture);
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
   if(!images.containsKey(e.getKey())){
    int[] id=new int[1];glGenTextures(1,id,0);glBindTexture(GL_TEXTURE_2D,id[0]);
    GLUtils.texImage2D(GL_TEXTURE_2D,0,b,0);
    glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_LINEAR_MIPMAP_LINEAR);
    // Blend masks store smooth weights. Avoid per-cell GPU mip generation.
    if(m.masks.contains(e.getKey()))glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_LINEAR);
    else glGenerateMipmap(GL_TEXTURE_2D);
    Image t=new Image();t.id=id[0];images.put(e.getKey(),t);known.add(e.getKey());
   }
   b.recycle();
  }
  m.images.clear();
  for(Part p:m.parts){
   p.vbo=buffer(GL_ARRAY_BUFFER,p.vertices);p.ibo=buffer(GL_ELEMENT_ARRAY_BUFFER,p.indices);p.vertices=p.indices=null;
   Image t=images.get(p.texture);t.refs++;
   if(p.kind==4){glBindTexture(GL_TEXTURE_2D,t.id);glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_WRAP_T,GL_CLAMP_TO_EDGE);}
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
  basic=new Program(false,false);actor=new Program(true,false);land=new Program(false,true);
  int[] id=new int[1];glGenBuffers(1,id,0);palette=id[0];glBindBuffer(GL_UNIFORM_BUFFER,palette);glBufferData(GL_UNIFORM_BUFFER,3840,null,GL_DYNAMIC_DRAW);glBindBufferBase(GL_UNIFORM_BUFFER,0,palette);
  glEnable(GL_DEPTH_TEST);glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA);
  glClearColor(.76f,.82f,.86f,1);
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
  Clip legs=d.legs>=0?m.clips.get(d.clip.equals("Crouch")?"Walk":"Run"):null;
  float l=legs==null?0:(d.legs-(float)Math.floor(d.legs))*(legs.frames-1);
  int aLeg=(int)l;float fLeg=l-aLeg;
  pose.clear();float mix=1;
  if(d.index>=0){
   if(lastClip[d.index]!=d.clip){fade[d.index]=lastClip[d.index]==null?1:0;lastClip[d.index]=d.clip;}
   mix=fade[d.index]=Math.min(1,fade[d.index]+dt*(d.clip.equals("Idle")?5:9));
  }
  for(int i=0;i<stride;i++){
   float v=c.keys[start+i]*(1-u)+c.keys[start+i+stride]*u;
   if(legs!=null&&i>=12&&i<156){
    int k=aLeg*stride+i;float step=legs.keys[k]*(1-fLeg)+legs.keys[k+stride]*fLeg;
    v=d.clip.equals("Crouch")?v*.56f+step*.44f:step;
   }
   if(d.index>=0){float[] old=previous[d.index];v=old[i]=v*mix+old[i]*(1-mix);}
   pose.put(v);
  }
  pose.flip();glBindBuffer(GL_UNIFORM_BUFFER,palette);glBufferSubData(GL_UNIFORM_BUFFER,0,stride*4,pose);
 }
 // Test the positive support vertex against each world-space clip plane.
 final float[] planes=new float[24];
 void planes(){
  for(int i=0;i<6;i++)for(int j=0;j<4;j++)planes[i*4+j]=vp[j*4+3]+(i%2==0?1:-1)*vp[j*4+i/2];
 }
 boolean outside(float[] b){
  for(int j=0;j<24;j+=4){
   float x=planes[j],y=planes[j+1],z=planes[j+2];
   if(x*b[x<0?0:3]+y*b[y<0?1:4]+z*b[z<0?2:5]+planes[j+3]<-.05f)return true;
  }
  return false;
 }
 final float[] skyMatrix=new float[16];
 void draw(Mesh m,Rig.Draw d,boolean foliage){
  Matrix.setIdentityM(model,0);
  if(d!=null){
   Matrix.translateM(model,0,d.x,d.y,-d.z);Matrix.rotateM(model,0,-d.yaw*57.29578f,0,1,0);Matrix.scaleM(model,0,d.scale,d.scale,d.scale);
   if(d.index>=0&&d.flash>0)Matrix.rotateM(model,0,-6*d.flash,1,0,0);
   if(m.bones!=0)animate(m,d);
  }
  for(Part p:m.parts){
   if(d==null&&(foliage!=(p.kind==1)||p.kind!=4&&outside(p.box)))continue;
   if(d!=null&&p.flag!=0&&(p.flag==5?!d.clip.equals("BowDraw"):d.item!=p.flag-1))continue;
   Program use=m.bones>0?actor:p.kind==2?land:basic;
   if(use!=active){
    glUseProgram(use.id);active=use;glUniformMatrix4fv(use.projection,1,false,vp,0);
    if(use==actor){glEnableVertexAttribArray(4);glEnableVertexAttribArray(5);}
    else{glDisableVertexAttribArray(4);glDisableVertexAttribArray(5);}
   }
   glUniformMatrix4fv(use.matrix,1,false,model,0);glUniform1i(use.kind,p.kind);if(use==land)glUniform1i(use.coast,p.flag);
   int style=d!=null&&d.index==0?current.style:0;
   float flash=d==null?0:d.flash;
   glUniform3f(use.dye,(style==2?1.12f:1)+flash*.65f,(style==2?.91f:1)+flash*.24f,style==1?1.16f:1);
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
 int previousTile=-1;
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
  // One extra strip near the closest edge. Keep a strict 12-cell maximum.
  float east=f.hx+1000-x*100,north=f.hz+1000-z*100;
  int ex=0,ez=0;
  if(Math.abs(east-50)>Math.abs(north-50)){
   ex=east<12?-1:east>88?1:0;
  }else ez=north<12?-1:north>88?1:0;
  if(previousTile!=f.tile){
   if(previousTile!=-1)Log.i("Dhara","CELL_CHANGE cached="+meshes.containsKey(Integer.toString(f.tile)));
   previousTile=f.tile;
  }
  int xmin=Math.max(0,x-1+Math.min(ex,0)),xmax=Math.min(19,x+1+Math.max(ex,0));
  int zmin=Math.max(0,z-1+Math.min(ez,0)),zmax=Math.min(19,z+1+Math.max(ez,0));
  for(Iterator<Mesh> it=meshes.values().iterator();it.hasNext();){
   Mesh m=it.next();if(!Character.isDigit(m.name.charAt(0)))continue;
   int id=Integer.parseInt(m.name);
   if(id%20<xmin||id%20>xmax||id/20<zmin||id/20>zmax){drop(m);it.remove();}
  }
  boolean ok=want("ground")!=null;ok&=want("dawn")!=null;
  ok&=want(Integer.toString(f.tile))!=null;
  String body=f.camp||f.quality==2?"courier":"travel";ok&=want(body)!=null;
  int size=0;
  for(int i=Math.max(0,x-1);i<=Math.min(19,x+1);i++)for(int j=Math.max(0,z-1);j<=Math.min(19,z+1);j++){
   Mesh m=want(Integer.toString(i+j*20));if(m!=null)region[size++]=m;else ok=false;
  }
  for(int i=0;i<f.count;i++)if(want(f.list[i].name)==null&&f.list[i].clip!=null)ok=false;
  if(ok&&loading.isEmpty()&&(ex!=0||ez!=0)){
   prefetch:for(int j=zmin;j<=zmax;j++)for(int i=xmin;i<=xmax;i++)
    if(want(Integer.toString(i+20*j))==null)break prefetch;
  }
  if(!meshes.containsKey("ground"))return;
  for(int i=0;i<scans.length;i++){glActiveTexture(GL_TEXTURE1+i);glBindTexture(GL_TEXTURE_2D,images.get(scans[i]).id);}
  glActiveTexture(GL_TEXTURE0);
  Matrix.perspectiveM(projection,0,f.fov,aspect,.09f,96);
  Mesh sky=meshes.get("dawn");
  if(sky!=null){
   System.arraycopy(f.view,0,skyMatrix,0,16);
   skyMatrix[12]=skyMatrix[13]=skyMatrix[14]=0;
   Matrix.multiplyMM(vp,0,projection,0,skyMatrix,0);
   glDisable(GL_DEPTH_TEST);draw(sky,null,false);glEnable(GL_DEPTH_TEST);active=null;
  }
  Matrix.multiplyMM(vp,0,projection,0,f.view,0);planes();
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
