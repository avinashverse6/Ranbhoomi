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
 // Two EGL contexts share names. Keep texture registry mutations and binds
 // mutually exclusive (including optional targets). Never hold during
 // image transfer, buffer draw, shader compilation or any sync wait.
 private static final Object textureRegistry=new Object();
 static void bind2D(int id){
  synchronized(textureRegistry){glBindTexture(GL_TEXTURE_2D,id);}
 }
 static void genTextures(int n,int[] names,int offset){
  synchronized(textureRegistry){glGenTextures(n,names,offset);}
 }
 static void deleteTextures(int n,int[] names,int offset){
  synchronized(textureRegistry){glDeleteTextures(n,names,offset);}
 }
 final Main app; final Rig.Motion motion;
 volatile Match ready; volatile int fps;volatile boolean restarted=true;
 volatile long simMicros;
 final ArrayBlockingQueue<Rig> spare=new ArrayBlockingQueue<>(3);
 final java.util.concurrent.atomic.AtomicReference<Rig> next=new java.util.concurrent.atomic.AtomicReference<>();
 Rig current;Match lastSource;
 Stage(Main main){app=main;
  tickets=app.profile&&app.getIntent().getBooleanExtra("thirdTicket",false)?3:2;
  slots=new Semaphore(tickets);
  motion=new Rig.Motion(main);for(int i=0;i<3;i++)spare.add(new Rig());}
 void submit(Match g,Hud h,long now){
  Rig f=spare.poll();if(f==null)return;
  motion.capture(f,g,h,now);Rig old=next.getAndSet(f);if(old!=null)spare.offer(old);
 }
 final ExecutorService io=Executors.newSingleThreadExecutor();
 // At most one tile decoding ahead of the active producer. No GL calls here.
 final ExecutorService decoder=Executors.newSingleThreadExecutor();
 final int tickets;
 final Semaphore slots;
 // Probe only. Depth includes running tasks. The IO and decoder lanes
 // each preserve FIFO order. Every request keeps its original identity.
 final java.util.concurrent.atomic.AtomicInteger ioDepth=new java.util.concurrent.atomic.AtomicInteger(),decodeDepth=new java.util.concurrent.atomic.AtomicInteger();
 void schedule(String lane,String name,boolean warm,int token,long request,Runnable task){
  boolean decode=lane.equals("decode")||lane.equals("portrait");
  ExecutorService executor=decode?decoder:io;
  if(!app.profile){executor.execute(task);return;}
  java.util.concurrent.atomic.AtomicInteger depth=decode?decodeDepth:ioDepth;
  int ahead=depth.getAndIncrement();
  long queuedAt=System.nanoTime();
  executor.execute(()->{
   long begin=System.nanoTime();
   int free=slots.availablePermits(),pendingCount=queued.size();
   try{task.run();}
   finally{
    long end=System.nanoTime();
    depth.decrementAndGet();
    Log.i("Dhara","QTRACE "+lane+" "+name+" "+request+" "+queuedAt+" "+begin+" "+end+" "+ahead+" "+free+" "+pendingCount+" "+tickets+" "+(warm?"warm":"demand")+" "+(stopped||generation!=token?"invalid":"live"));
   }
  });
 }
 // Profiling only. Capture publication times before enqueueing. Never block a frame on logcat.
 final java.util.concurrent.atomic.AtomicInteger lostLogs=new java.util.concurrent.atomic.AtomicInteger();
 final ThreadPoolExecutor cellLogs=new ThreadPoolExecutor(0,1,10,TimeUnit.SECONDS,
   new ArrayBlockingQueue<Runnable>(32),(task,pool)->lostLogs.incrementAndGet());
 volatile TransferContext transfer;
 volatile boolean localOnly,splitMasks;
 volatile boolean stopped;
 void stop(){
  stopped=true;generation++;queued.clear();
  TransferContext last=transfer;
  if(last!=null)io.execute(last::close);
  decoder.shutdownNow();io.shutdown();cellLogs.shutdown();
 }
 int shader(int type,String src){
  int id=glCreateShader(type);glShaderSource(id,"#version 300 es\n"+src);glCompileShader(id);
  int[] ok=new int[1];glGetShaderiv(id,GL_COMPILE_STATUS,ok,0);
  if(ok[0]==0){String log=glGetShaderInfoLog(id);glDeleteShader(id);throw new IllegalStateException(log);}return id;
 }
 static final String ATTR="layout(location=0) in vec3 pos; layout(location=1) in vec2 uv;layout(location=2) in vec4 tint;layout(location=3) in vec3 normal;uniform mat4 vp,model; out vec2 st;out vec4 color;out float fog;out vec3 world;out float slope;";
 static final String PLATE_LIGHT="vec3 V=-normalize(vec3(vp[0][3],vp[1][3],vp[2][3]));vec3 L=normalize(vec3(-.64,.67,.38));float rim=1.-min(1.,abs(dot(N,V)));color.rgb+=rim*rim*mix(vec3(.072,.086,.105),vec3(.17,.183,.19),max(dot(N,L),0.));if(metal>0.){float rough=mix(.86,.34,metal);float a2=rough*rough;a2*=a2;vec3 H=V+L;float h=max(0.,dot(N,H)*inversesqrt(max(.0001,dot(H,H))));float k=1.+h*h*(a2-1.);vec3 F=mix(vec3(.04),tint.rgb*tint.rgb,metal);color.rgb=color.rgb*(1.-.3*metal)+sqrt(F*min(.48,.042*a2*max(0.,dot(N,L))/(k*k)));}gl_Position=vp*w;";
 static final String SKIN="layout(location=4) in vec4 ids;layout(location=5) in vec4 weights;layout(std140) uniform Palette{vec4 rows[240];};";
 static final String VS="vec4 w=model*vec4(p,1.);world=w.xyz;vec3 N=normalize(mat3(model)*n);slope=N.y;float a=.78+.42*max(0.,dot(N,vec3(-.64,.67,.38)))+.075*N.y;color=vec4(tint.rgb*a*vec3(1.025,.992,.961),tint.a);gl_Position=vp*w;st=uv;fog=smoothstep(29.,92.,gl_Position.w);}";
 static final String BONE="mat3x4 b=mat3x4(0.);for(int i=0;i<4;i++){if(weights[i]==0.)continue;int j=int(ids[i])*3;b+=weights[i]*mat3x4(rows[j],rows[j+1],rows[j+2]);}vec3 p=vec4(pos,1.)*b;vec3 n=vec4(normal,0.)*b;";
 static final String FS="precision highp float;in vec2 st;in vec4 color;in float fog;in vec3 world;in float slope;uniform sampler2D tex;uniform int kind;uniform vec3 dye;uniform vec2 tile;out vec4 result;";
 static final String SURFACE="void main(){vec4 a=texture(tex,st);if(kind==4){result=a;return;}if(kind==6){float shade=texture(tex,(tile+st)/vec2(16.,32.)).r;result=vec4(.065,.074,.095,shade*(1.-fog));return;}if(kind==5&&a.a<.12)discard;if(kind==1&&a.a<.38)discard;vec3 c=a.rgb*color.rgb*dye;result=vec4(mix(c,vec3(.76,.82,.86),fog),a.a*color.a);}";
 // Alpha stores a surveyed local tree index on this mesh only.
 static final String CROWN="void main(){vec4 a=texture(tex,st);if(a.a<.38)discard;result=vec4(mix(a.rgb*color.rgb*dye,vec3(.76,.82,.86),fog),a.a);}";
 static final String CULL_TREE="int treeId=int(tint.a*255.+.5);if((nearTrees[treeId/32]&(1u<<uint(treeId%32)))!=0u){gl_Position=vec4(2.,2.,2.,1.);return;}";
 static final String LAND="uniform sampler2D grass,soil,track,stone,shore;uniform int coast;void main(){vec3 m=texture(tex,st).rgb;vec2 p=world.xz;vec3 c=texture(grass,p*.16,-.38).rgb*vec3(.82,.89,.58);if((coast&4)!=0)c=mix(c,texture(soil,p*.17).rgb*vec3(.99,.77,.52),m.g);if((coast&2)!=0)c=mix(c,texture(stone,p*.13).rgb*.86,smoothstep(.02,.18,1.-slope));if((coast&1)!=0)c=mix(c,texture(shore,p*.22).rgb,1.-smoothstep(.1,2.1,world.y));if((coast&8)!=0)c=mix(c,texture(track,p*.20,-.32).rgb*vec3(1.13,.96,.74),m.r);result=vec4(mix(c*color.rgb*m.b*1.13,vec3(.76,.82,.86),fog),1.);}";
 // Sunlit dielectric GGX lobe over the existing diffuse lighting. No extra samples.
 // Decode authored colour only. Masks, normals and roughness stay linear.
 static final String TRANSFER=
  "vec3 decodeSRGB(vec3 a){return mix(a/12.92,pow((a+.055)/1.055,vec3(2.4)),step(.04045,a));}"+
  "vec3 encodeSRGB(vec3 a){a=max(vec3(0.),a);return mix(12.92*a,1.055*pow(a,vec3(1./2.4))-.055,step(.0031308,a));}";
 static final String EARTH=TRANSFER+
  "in vec2 lightTerms;uniform sampler2D grass,soil,track,stone,shore;uniform int coast;void main(){"+
  "vec3 m=texture(tex,st).rgb;vec2 p=world.xz;vec4 a=texture(grass,p*.16,-.38)*vec4(.82,.89,.58,1.);"+
  "if((coast&4)!=0)a=mix(a,texture(soil,p*.17)*vec4(.99,.77,.52,1.),m.g);"+
  "if((coast&2)!=0)a=mix(a,texture(stone,p*.13)*vec4(.86,.86,.86,1.),smoothstep(.02,.18,1.-slope));"+
  "if((coast&1)!=0)a=mix(a,texture(shore,p*.22),1.-smoothstep(.1,2.1,world.y));"+
  "if((coast&8)!=0)a=mix(a,texture(track,p*.20,-.32)*vec4(1.13,.96,.74,1.),m.r);"+
  "float q=a.a*a.a;q*=q;float b=lightTerms.x*(q-1.)+1.;"+
  "float spec=min(.066,lightTerms.y*q/(b*b));"+
  "vec3 gain=color.rgb*1.13;vec3 lit=encodeSRGB(decodeSRGB(a.rgb)*gain*gain+spec*vec3(1.,.96,.88));"+
  "result=vec4(mix(lit*m.b,vec3(.76,.82,.86),fog),1.);}";
 // Interpolate smooth GGX geometry terms. Keep the material response per pixel.
 static final String GROUND_VERTEX=
  "vec3 viewDir=normalize(eye-world),sun=normalize(vec3(-.64,.67,.38)),halfDir=normalize(sun+viewDir);"+
  "float nv=max(.03,dot(N,viewDir)),nl=max(0.,dot(N,sun)),nh=max(0.,dot(N,halfDir));"+
  "float f0=.04+.96*pow(clamp(1.-dot(viewDir,halfDir),0.,1.),5.);"+
  "lightTerms=vec2(nh*nh,f0*nl/(12.56637*mix(nv,1.,.36)*mix(nl,1.,.36)));"+
  "color.rgb=mix(color.rgb,vec3(dot(color.rgb,vec3(.21,.72,.07))),.045);";
 Optics optics; Program reflected,river; boolean reflecting,mirrorActive;
 static final String REFLECT="void main(){if(world.y<.02)discard;result=vec4(mix(texture(tex,st).rgb*color.rgb,vec3(.76,.82,.86),fog),1.);}";
 static final String HALO=
  "uniform float radiance;void main(){float a=texture(tex,vec2(mix(.015,.985,st.x),.5)).r;result=vec4(vec3(1.,.64,.18)*radiance,a*(1.-fog)*.72);}";
 static final String STONE=TRANSFER+
  "uniform sampler2D details;uniform vec3 eye;void main(){"+
  "vec4 a=texture(details,st);vec3 albedo=texture(tex,st).rgb;"+
  "vec3 x=dFdx(world),y=dFdy(world);vec2 u=dFdx(st),v=dFdy(st);"+
  "float handed=sign(u.x*v.y-u.y*v.x);vec3 N=normalize(cross(x,y));"+
  "vec3 t=x*v.y-y*u.y;t=t*inversesqrt(max(1.e-18,dot(t,t)))*handed;"+
  "vec2 xy=(a.rg*2.-1.)*.76;vec3 n=normalize(t*xy.x+cross(N,t)*handed*xy.y+N*sqrt(max(.02,1.-dot(xy,xy))));"+
  "vec3 V=normalize(eye-world),L=normalize(vec3(-.64,.67,.38)),H=normalize(V+L);"+
  "float nv=max(.02,dot(n,V)),nl=max(0.,dot(n,L)),nh=max(0.,dot(n,H));"+
  "float rough=clamp(a.a,.35,1.),q=rough*rough;q*=q;float b=nh*nh*(q-1.)+1.;"+
  "float k=(rough+1.)*(rough+1.)*.125,f=.04+.96*pow(clamp(1.-dot(V,H),0.,1.),5.);"+
  "float spec=q*f*nl/(12.56637*b*b*mix(nv,1.,k)*mix(nl,1.,k));"+
  "vec3 lit=decodeSRGB(albedo)*color.rgb*color.rgb*mix(.63,1.,a.b)*(1.+.65*(nl-max(0.,dot(N,L))));"+
  "result=vec4(mix(encodeSRGB(lit+min(spec,.08)),vec3(.76,.82,.86),fog),1.);}";
 static final String RIVER=
  "uniform highp vec3 eye;void main(){vec3 delta=eye-world;float d=max(.1,length(delta));vec3 v=delta/d;"+
  "vec3 wave=texture(tex,world.xz/13.).rgb-.5;float tilt=dot(wave.rg,v.zx);"+
  "float f=1.-clamp(v.y+.19*tilt,0.,1.);f*=f;f*=f;"+
  "vec3 a=mix(vec3(.13,.325,.31),vec3(.24,.48,.475),.44+wave.b*.57+tilt*.55);"+
  "vec3 sky=vec3(.69,.79,.84)+wave.r*.19;"+
  "vec3 c=mix(a,sky,.07+.79*f)+.14*smoothstep(.18,.37,tilt);"+
  "result=vec4(mix(c,vec3(.76,.82,.86),smoothstep(38.,92.,d)),1.);}";
 static final String WATER="uniform sampler2D mirrored;uniform vec2 pixelScale;"+
  "uniform highp vec3 eye;void main(){vec3 v=normalize(eye-world);"+
  "vec3 wave=texture(tex,world.xz/13.).rgb-.5;float swell=.21*dot(wave.rg,v.zx);"+
  "float f=pow(1.-clamp(v.y+swell,0.,1.),4.);"+
  "vec3 c=mix(vec3(.115,.35,.372),vec3(.70,.79,.84),.12+.73*f);"+
  // Intersect the reflected view with a simplified vertical bridge elevation.
  "vec2 centre=world.z>360.?vec2(33.,645.):world.z> -160.?vec2(-63.,82.):vec2(-52.,-404.);"+
  "vec2 d=world.xz-centre;float side=sign(d.y);float distance=abs(d.y)-3.95;"+
  "float along=distance/max(.02,side*v.z);float height=along*v.y+swell*6.;"+
  "float offset=d.x-along*v.x+swell*3.;float pier=abs(mod(offset+5.,10.)-5.);"+
  "float span=1.-smoothstep(55.,57.,abs(offset));float deck=1.-smoothstep(.22,.41,abs(height-2.43));"+
  "float posts=(1.-smoothstep(.83,1.12,pier))*(1.-smoothstep(2.2,2.48,height));"+
  "float rail=1.-smoothstep(.065,.20,abs(height-3.6));"+
  "float shape=span*max(deck,max(posts,rail))*step(0.,distance)*step(.02,side*v.z);"+
  "if(pixelScale.x>0.){vec2 uv=gl_FragCoord.xy*pixelScale;c=mix(c,texture(mirrored,uv+vec2(.06,.13)*swell).rgb,.18+.65*f);}else c=mix(c,vec3(.15,.18,.18),shape*(.25+.5*f));"+
  "c+=wave.b*.054+.095*smoothstep(.035,.082,swell);result=vec4(mix(c,vec3(.76,.82,.86),smoothstep(38.,92.,length(eye-world))),1.);}";
 final float[] inverseCamera=new float[16];
 // Uniforms persist per linked program. Recreating the context also
 // recreates these caches. Dynamic transforms are shared only within one draw.
 boolean reuseState;Program horizon;
 long drawSerial,uniformSaved,uniformSent;
 final class Program{
  long lastModel=-1;
  int lastKind=-1,lastCoast=-1,lastStyle=-1;
  float lastFlash=-1;
  void inputs(long serial,int kindValue,int style,float flash,int flag,boolean ground){
   if(!reuseState||serial!=lastModel){
    glUniformMatrix4fv(matrix,copies,false,copies>1?placements:model,0);
    lastModel=serial;uniformSent++;
   }else uniformSaved++;
   if(!reuseState||kind>=0&&kindValue!=lastKind){
    glUniform1i(kind,kindValue);lastKind=kindValue;uniformSent++;
   }else uniformSaved++;
   if(ground){
    if(!reuseState||coast>=0&&flag!=lastCoast){
     glUniform1i(coast,flag);lastCoast=flag;uniformSent++;
    }else uniformSaved++;
   }
   if(!reuseState||dye>=0&&(style!=lastStyle||flash!=lastFlash)){
    glUniform3f(dye,(style==2?1.12f:1)+flash*.65f,(style==2?.91f:1)+flash*.24f,style==1?1.16f:1);
    lastStyle=style;lastFlash=flash;uniformSent++;
   }else uniformSaved++;
  }
  int metal,id,matrix,projection,kind,dye,coast,tile,eye;
  Program(boolean skin,boolean land){this(skin,land,false);}
  Program(boolean skin,boolean land,boolean solid){this(skin,land,solid,false);}
  Program(boolean skin,boolean land,boolean solid,boolean group){this(skin,land,solid,group,null);}
  Program(boolean skin,boolean land,boolean solid,boolean group,String surface){this(skin,land,solid,group,surface,false);}
  Program(boolean skin,boolean land,boolean solid,boolean group,String surface,boolean plated){
   id=glCreateProgram();int vs=0,fs=0;
   try{
   glAttachShader(id,vs=shader(GL_VERTEX_SHADER,ATTR+((surface==CROWN||surface==GLIDE_CROWN)?"uniform highp uvec3 nearTrees;":"")+(surface==EARTH?"uniform vec3 eye;out vec2 lightTerms;":"")+(skin?(plated?"uniform highp float metal;":"")+SKIN:"")+(group?"uniform mat4 placements[24];":"")+"void main(){"+((surface==CROWN||surface==GLIDE_CROWN)?CULL_TREE:"")+(group?"mat4 localModel=placements[gl_InstanceID];":"")+(skin&&!(app.profile&&app.probe==7)?BONE:"vec3 p=pos,n=normal;")+(skin?VS.replace("float a=.78","float a=.91").replace("gl_Position=vp*w;",plated?PLATE_LIGHT:"float rim=1.-abs(dot(N,normalize(vec3(vp[0][3],vp[1][3],vp[2][3]))));color.rgb+=rim*rim*vec3(.145,.158,.185);gl_Position=vp*w;"):group?VS.replace("model","localModel"):surface==EARTH?VS.replace("st=uv;","st=uv;"+GROUND_VERTEX):VS)));
   glAttachShader(id,fs=shader(GL_FRAGMENT_SHADER,FS+(surface!=null?surface:land?(app.profile&&(app.probe==6||app.probe==19)?"void main(){result=vec4(mix(color.rgb,vec3(.76,.82,.86),fog),1.);}":LAND):solid?"void main(){vec4 a=texture(tex,st);result=vec4(mix(a.rgb*color.rgb*dye,vec3(.76,.82,.86),fog),1.);}":SURFACE)));
   glLinkProgram(id);int[] ok=new int[1];glGetProgramiv(id,GL_LINK_STATUS,ok,0);
   if(ok[0]==0)throw new IllegalStateException(glGetProgramInfoLog(id));
   }catch(IllegalStateException bad){glDeleteProgram(id);throw bad;}
   finally{if(vs!=0)glDeleteShader(vs);if(fs!=0)glDeleteShader(fs);}
   glUseProgram(id);matrix=loc(group?"placements[0]":"model");projection=loc("vp");kind=loc("kind");dye=loc("dye");coast=loc("coast");tile=loc("tile");eye=loc("eye");metal=loc("metal");
   if(skin&&!(app.profile&&app.probe==7))glUniformBlockBinding(id,glGetUniformBlockIndex(id,"Palette"),0);
   if(surface==STONE)glUniform1i(loc("details"),6);
   if(surface==WATER)glUniform1i(loc("mirrored"),7);String[] samplers={"tex","grass","soil","track","stone","shore"};
   for(int i=0;i<samplers.length;i++)glUniform1i(loc(samplers[i]),i);
  }
  int loc(String n){return glGetUniformLocation(id,n);}
 }
 boolean surfaceFailed,mirrorFailed,premiumFrame;
 void prepareMaterials(boolean requested,int flags){
  premiumFrame=requested&&!surfaceFailed;
  if(!premiumFrame)return;
  if(earth==null){
   try{
    stone=new Program(false,false,false,false,STONE);
    groupStone=new Program(false,false,false,true,STONE);
    if(app.profile&&app.getIntent().getBooleanExtra("testfailMaterial",false))
     throw new IllegalStateException("test material unavailable");
    water=new Program(false,false,false,false,WATER);
    earth=new Program(false,false,false,false,EARTH);
   }catch(IllegalStateException bad){
    for(Program part:new Program[]{stone,groupStone,water,earth})if(part!=null)glDeleteProgram(part.id);
    stone=groupStone=water=earth=null;surfaceFailed=true;premiumFrame=false;
    Log.w("Dhara","SURFACE fallback "+bad.getMessage());
   }finally{active=null;}
  }
  if(clothProgram==null&&!clothFailed){
   try{clothProgram=new Program(true,false,false,false,STONE);}
   catch(IllegalStateException bad){clothFailed=true;Log.w("Dhara","Fabric fallback "+bad.getMessage());}
   finally{active=null;}
  }
  if(premiumFrame&&plateProgram==null&&!plateFailed){
   try{plateProgram=new Program(true,false,true,false,null,true);}
   catch(IllegalStateException bad){plateFailed=true;Log.w("Dhara","Plate fallback "+bad.getMessage());}
   finally{active=null;}
  }
  if(premiumFrame&&(flags&Optics.MIRROR)!=0&&!mirrorFailed&&reflected==null){
   try{reflected=new Program(false,false,false,false,REFLECT);}
   catch(IllegalStateException bad){mirrorFailed=true;Log.w("Dhara","MIRROR fallback "+bad.getMessage());}
   finally{active=null;}
  }
 }
 int heroPass;
 Program transition,groupFade,groupStone,crownProgram,clothProgram;
 boolean clothFailed,packSeen,quiltSeen;
 int nearLocation,glideNear,glideLens;
 Program glideCrown;
 static final String GLIDE_CROWN="uniform vec3 lens;"+
  CROWN.replace("void main(){","void main(){"+
   "vec2 screen=(gl_FragCoord.xy-.5*lens.xy)/lens.y;"+
   "float radius=length((screen-vec2(0.,.10))*vec2(1.18,.84));"+
   "float block=(1.-smoothstep(.21,.43,radius))*(1.-smoothstep(lens.z-.65,lens.z+.45,1./gl_FragCoord.w));"+
   "if(block>fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))))discard;");
 final int[] nearTrees=new int[1200],priorTrees=new int[1200];
 Program plateProgram;boolean plateFailed;
 Program skinSolid,opaque,basic,actor,land,active,grouped,earth,water,halo,stone;
 static final String[] scans={"grass_ground","brown_mud_03","grass_path_2","rocky_terrain_02","ganges_river_pebbles"};
 static final class Clip {int frames;float[] keys;}
 static final class Image {int id,refs;long payload;boolean dormant;}
 volatile boolean terrainBlocks,weightBlocks,rivalBlocks;
 static final int ETC_RGBA=0x9278; // GLES 3 GL_COMPRESSED_RGBA8_ETC2_EAC
 static boolean blockSupport(){
  int[] n=new int[1];glGetIntegerv(GL_NUM_COMPRESSED_TEXTURE_FORMATS,n,0);
  if(n[0]<1||n[0]>4096)return false;
  int[] formats=new int[n[0]];glGetIntegerv(GL_COMPRESSED_TEXTURE_FORMATS,formats,0);
  for(int format:formats)if(format==ETC_RGBA){
   genTextures(1,n,0);bind2D(n[0]);
   glTexStorage2D(GL_TEXTURE_2D,1,ETC_RGBA,4,4);
   glCompressedTexSubImage2D(GL_TEXTURE_2D,0,0,0,4,4,ETC_RGBA,16,ByteBuffer.allocateDirect(16));
   bind2D(0);deleteTextures(1,n,0);
   return glGetError()==GL_NO_ERROR;
  }
  return false;
 }
 static final class Transfer {
  boolean compressed;
  int format(){return compressed?ETC_RGBA:GL_RGBA8;}
  int size(int width,int height){return compressed?((width+3)/4)*((height+3)/4)*16:width*height*4;}
  int uploadRows(int rows){
   int amount=size(w,rows);
   if(compressed)glCompressedTexSubImage2D(GL_TEXTURE_2D,level,0,row,w,rows,ETC_RGBA,amount,bytes);
   else glTexSubImage2D(GL_TEXTURE_2D,level,0,row,w,rows,GL_RGBA,GL_UNSIGNED_BYTE,bytes);
   return amount;
  }
  int payload;ByteBuffer bytes;int w,h,id,row,level,levels;}
 Mesh pending;
 int uploadBytes;
 static final class Part {int vao,kind,flag,count,vbo,ibo,vertexOffset,indexOffset;float[] box=new float[6];String texture,relief;ByteBuffer vertices,indices;}
 static final class Mesh {
  int[] boundaries;
  // Yaw-invariant envelope from actual packed part extents, worker-owned until ready.
  float radius,lower=Float.POSITIVE_INFINITY,upper=Float.NEGATIVE_INFINITY;
  long dispatched,reading,loaded,decoded,staging,textureNs,fenceNs;
  long prepared,requested,payload,maskBytes;boolean staged,compact;int token,treeOffset;String name;int bones,part,vertexBuffer,indexBuffer;ByteBuffer vertexData,indexData;Part[] parts;final HashMap<String,Clip> clips=new HashMap<>();
  final HashSet<String> masks=new HashSet<>();final LinkedHashMap<String,Transfer> images=new LinkedHashMap<>();
 }
 final Map<String,Image> images=new HashMap<>();
 final Map<String,Mesh> meshes=new HashMap<>();
 final Set<String> loading=new HashSet<>();
 final ArrayBlockingQueue<Mesh> queued=new ArrayBlockingQueue<>(3);
 final Set<String> known=ConcurrentHashMap.newKeySet();
 volatile int generation;volatile RuntimeException failure;
 static String string(ByteBuffer b){byte[] a=new byte[b.getInt()];b.get(a);return new String(a,java.nio.charset.StandardCharsets.US_ASCII);}
 static ByteBuffer chunk(ByteBuffer b,int n){ByteBuffer out=ByteBuffer.allocateDirect(n).order(ByteOrder.nativeOrder());out.put(b.array(),b.position(),n);out.flip();b.position(b.position()+n);return out;}
 boolean faultTest;
 final java.util.concurrent.atomic.AtomicBoolean injectMask=new java.util.concurrent.atomic.AtomicBoolean();
 Transfer pixels(String key,boolean mask){
  try{return preferredPixels(key,mask);}
  catch(IllegalStateException|IllegalArgumentException|java.nio.BufferOverflowException bad){
   // Never pass null or an empty transfer to the GL thread. Neutral packed
   // normals and masks have different semantics from a colour sample.
   boolean normal=key.startsWith("relief-")||key.equals("fortSurface");
   int rgba=mask?0x0000e2ff:normal?0x8080ffdf:0xd1c9baff;
   for(String scan:scans)if(scan.equals(key))rgba=key.equals(scans[0])?0x849752df:0xab926bdf;
   Transfer t=new Transfer();t.w=t.h=t.levels=1;t.payload=4;
   t.bytes=ByteBuffer.allocateDirect(4);t.bytes.putInt(rgba);t.bytes.flip();
   Log.w("Dhara","RECOVER pixels "+(mask?"mask":normal?"detail":"colour"));
   return t;
  }
 }
 Transfer preferredPixels(String key,boolean mask){
  if(weightBlocks&&mask){
   try{return loadPixels(key+".weights",true,true);}
   catch(IllegalStateException missing){Log.w("Dhara","Weight fallback "+key);}
  }
  if(!mask&&key.startsWith("rival_")){
   Transfer result=null;
   if(rivalBlocks)try{result=loadPixels(key+".etc",false,true);}
   catch(IllegalStateException missing){Log.w("Dhara","Rival fallback "+key);}
   if(result==null)result=loadPixels(key,false,false);
   if(app.profile)Log.i("Dhara","RIVAL_IMAGE "+result.compressed+" "+result.payload+" "+key);
   return result;
  }
  if(terrainBlocks&&!mask)for(String scan:scans)if(scan.equals(key)){
   try{Transfer blocks=loadPixels(key+".etc",false,true);if(app.profile)Log.i("Dhara","BLOCK_CHAIN "+key+" "+blocks.payload);return blocks;}
   catch(IllegalStateException missing){Log.w("Dhara","Terrain fallback "+key);break;}
  }
  return loadPixels(key,mask,false);
 }
 Transfer loadPixels(String key,boolean mask,boolean compressed){
  Transfer t=new Transfer();t.compressed=compressed;
  if(mask&&!compressed){
   byte[] raw=injectMask.getAndSet(false)?new byte[]{1,2,3}:app.bytes(key);
   BitmapFactory.Options opt=new BitmapFactory.Options();
   opt.inJustDecodeBounds=true;opt.inScaled=false;
   BitmapFactory.decodeByteArray(raw,0,raw.length,opt);
   if(opt.outWidth<1||opt.outHeight<1||opt.outWidth>1024||opt.outHeight>1024)
    throw new IllegalStateException("mask bounds");
   opt.inJustDecodeBounds=false;opt.inPreferredConfig=Bitmap.Config.ARGB_8888;
   Bitmap b=BitmapFactory.decodeByteArray(raw,0,raw.length,opt);
   if(b==null)throw new IllegalStateException("mask decode");
   try{
    t.w=b.getWidth();t.h=b.getHeight();t.levels=1;
    if(b.getConfig()!=Bitmap.Config.ARGB_8888||b.getRowBytes()!=4*t.w)
     throw new IllegalStateException("mask layout");
    t.bytes=ByteBuffer.allocateDirect(t.w*t.h*4);
    b.copyPixelsToBuffer(t.bytes);t.bytes.flip();t.payload=t.bytes.capacity();
    return t;
   }finally{b.recycle();}
  }
  try(java.io.DataInputStream in=new java.io.DataInputStream(app.getAssets().open(key))){
   t.w=Integer.reverseBytes(in.readInt());t.h=Integer.reverseBytes(in.readInt());
   if(t.w<1||t.h<1||t.w>4096||t.h>4096||(long)t.w*t.h>4194304L)
    throw new IllegalStateException("texture bounds");
   if(compressed&&(t.w!=t.h||(mask?t.w!=256&&t.w!=512:t.w!=1024)))throw new IllegalStateException(key);
   int size=0;
   for(int w=t.w,h=t.h;;w=Math.max(1,w/2),h=Math.max(1,h/2)){
    t.levels++;size+=t.size(w,h);if(mask||w==1&&h==1)break;
   }
   t.bytes=ByteBuffer.allocateDirect(size);
   byte[] block=new byte[Math.min(65536,size)];
   while(t.bytes.hasRemaining()){
    int count=Math.min(t.bytes.remaining(),block.length);
    in.readFully(block,0,count);t.bytes.put(block,0,count);
   }
   if(in.read()!=-1)throw new IllegalStateException(key);
   t.bytes.flip();t.payload=t.bytes.capacity();return t;
  }catch(java.io.IOException e){throw new IllegalStateException(key,e);}
 }
 Mesh read(String n){
  try{return readOnce(n);}
  catch(IllegalStateException|java.nio.BufferUnderflowException first){
   Log.w("Dhara","Retrying mesh read once");
   return readOnce(n);
  }
 }
 Mesh readOnce(String n){
  Mesh m=new Mesh();m.name=n;
  if(n.equals("fortSurface")){
   String names=new String(app.bytes("relief-list"),java.nio.charset.StandardCharsets.US_ASCII);
   for(String key:names.split(" ")){
    String detail="relief-"+key;
    m.images.put(detail,pixels(detail,false));
   }
   m.images.put(n,pixels(n,false));m.parts=new Part[0];return m;
  }
  if(n.equals("ground")){
   m.images.put(SurveyCover.KEY,SurveyCover.encode(app.bytes("cover-field")));
   for(String key:scans)m.images.put(key,pixels(key,false));m.parts=new Part[0];return m;
  }
  if(app.profile)m.reading=System.nanoTime();
  ByteBuffer b=ByteBuffer.wrap(app.bytes(n+".mesh")).order(ByteOrder.LITTLE_ENDIAN);
  if(app.profile)m.loaded=System.nanoTime();
  m.bones=b.getInt();int clips=b.getInt();m.parts=new Part[b.getInt()];
  for(int i=0;i<clips;i++){
   String key=string(b).replace(n+"_","");Clip c=new Clip();c.frames=b.getInt();c.keys=new float[c.frames*m.bones*12];
   b.asFloatBuffer().get(c.keys);b.position(b.position()+c.keys.length*4);m.clips.put(key,c);
  }
  // Pack the cell on the I/O worker. Preserve local indices, align each
  // vertex range to its stride and keep independent culling per part.
  boolean cell=m.compact=Character.isDigit(n.charAt(0))||n.equals("Continuity");
  if(cell&&!n.equals("Continuity"))m.treeOffset=Integer.parseInt(n)*3;
  int vertexBytes=0,indexBytes=0;
  for(int i=0;i<m.parts.length;i++){
   Part p=m.parts[i]=new Part();p.kind=b.getInt();p.flag=b.getInt();int size=b.getInt();p.count=b.getInt();p.texture=string(b);for(int j=0;j<6;j++)p.box[j]=b.getFloat();
   if(!cell&&m.bones==0){
    float[] bnd=p.box;
    float rx=Math.max(Math.abs(bnd[0]),Math.abs(bnd[3])),rz=Math.max(Math.abs(bnd[2]),Math.abs(bnd[5]));
    m.radius=Math.max(m.radius,(float)Math.sqrt(rx*rx+rz*rz));
    m.lower=Math.min(m.lower,bnd[1]);m.upper=Math.max(m.upper,bnd[4]);
   }
   m.payload+=(long)size*(cell?32:m.bones>0?80:48)+(long)p.count*(cell?2:4);
   if(cell){
    if(m.bones!=0)throw new IllegalStateException(n);
    p.vertexOffset=b.position();b.position(b.position()+size*32);
    p.indexOffset=b.position();b.position(b.position()+p.count*2);
    vertexBytes+=size*32;indexBytes+=p.count*2;
   }else{
    p.vertices=chunk(b,size*(m.bones>0?80:48));p.indices=chunk(b,p.count*4);
   }
   if((cell||n.startsWith("prop")||n.equals("Skiff")||n.equals("Mare")||n.equals("Rath")||n.equals("travel")||n.equals("courier"))&&p.kind==0)p.relief="relief-"+p.texture;
   if(p.kind==2)m.masks.add(p.texture);
   if(p.kind==2||!known.contains(p.texture)&&!m.images.containsKey(p.texture)){
    long stamp=app.profile?System.nanoTime():0;
    m.images.put(p.texture,pixels(p.texture,p.kind==2));
    if(app.profile)m.textureNs+=System.nanoTime()-stamp;
   }
  }
  if(b.hasRemaining())throw new IllegalStateException(n);
  if(n.equals("Continuity")){
   m.boundaries=new int[401];
   int j=0;
   for(int tile=0;tile<400;tile++){
    while(j<m.parts.length&&m.parts[j].flag==tile+1)j++;
    m.boundaries[tile+1]=j;
   }
   if(j!=m.parts.length)throw new IllegalStateException("Unsorted district ranges");
  }
  if(cell&&m.parts.length>0){
   m.vertexData=ByteBuffer.allocateDirect(vertexBytes).order(ByteOrder.nativeOrder());
   m.indexData=ByteBuffer.allocateDirect(indexBytes).order(ByteOrder.nativeOrder());
   for(Part p:m.parts){
    int v=p.vertexOffset,i=p.indexOffset;
    p.vertexOffset=m.vertexData.position();p.indexOffset=m.indexData.position();
    m.vertexData.put(b.array(),v,i-v);m.indexData.put(b.array(),i,p.count*2);
   }
   m.vertexData.flip();m.indexData.flip();
  }
  if(app.profile)m.decoded=System.nanoTime();
  return m;
 }
 String warming;
 Mesh want(String name){return want(name,false);}
 Mesh want(String name,boolean warm){return want(name,warm,false);}
 Mesh want(String name,boolean warm,boolean burst){
  Mesh m=meshes.get(name);if(m!=null)return m;
  if(loading.size()<10&&loading.add(name)){
   int token=generation;long requested=System.nanoTime();
   if(app.profile&&Character.isDigit(name.charAt(0))){
    if(warm)warming=name;
    Log.i("Dhara","CELL_REQUEST "+name+" "+requested+" "+(warm?"warm":"demand")+" "+warming);
   }
   TransferContext worker=transfer;
   // A pickup or ride entering the view can block the same queue as terrain.
   // Keep startup on the existing path. No speculative global loading.
   boolean async=!localOnly&&ready!=null&&!name.equals("ground")&&!name.equals("dawn");
   if(async&&Character.isDigit(name.charAt(0))){
    schedule("decode",name,warm,token,requested,()->{
     boolean reserved=false;
     try{
      if(stopped||token!=generation)return;
      long dispatch=app.profile?System.nanoTime():0;
      // One serial decoder can borrow a third slot only for a demand
      // burst, and only while no completed transfer is waiting to integrate.
      int gate=tickets==3&&(!burst||!queued.isEmpty()||System.nanoTime()<trimUntil)?2:1;
      slots.acquire(gate);reserved=true;
      if(gate==2)slots.release();
      if(app.profile&&tickets==3&&burst)Log.i("Dhara","BURST "+requested+" "+gate);
      if(stopped||token!=generation)return;
      Mesh value=read(name);value.dispatched=dispatch;
      if(stopped||token!=generation)return;
      schedule("stage",name,warm,token,requested,()->{
       try{publish(value,worker,true,token,requested);}
       finally{slots.release();}
      });
      reserved=false;
     }catch(InterruptedException ignored){Thread.currentThread().interrupt();}
     catch(RuntimeException e){if(!stopped&&token==generation)failure=e;}
     finally{if(reserved)slots.release();}
    });
   }else{
    // The nine initial scenery cells already occupy the direct queue.
    // Overlap exactly one CPU-only portrait read on the idle decoder.
    // Do not give it a GL context. Keep the existing bounded publish queue.
    Runtime rt=Runtime.getRuntime();
    boolean portrait=ready==null&&name.equals("courier")&&!localOnly
       &&System.nanoTime()>=trimUntil&&rt.maxMemory()-rt.totalMemory()+rt.freeMemory()>=64L*1024*1024;
    schedule(portrait?"portrait":"direct",name,warm,token,requested,()->{
    try{if(!stopped&&token==generation)publish(read(name),worker,async,token,requested);}
    catch(RuntimeException e){if(!stopped&&token==generation)failure=e;}
    });
   }
  }
  return null;
 }
 void publish(Mesh value,TransferContext worker,boolean async,int token,long requested){
  try{
   if(token!=generation||stopped)return;
   if(app.profile)value.staging=System.nanoTime();
   value.token=token;value.requested=requested;
   if(async&&!localOnly&&worker.bind())stageBuffers(value);
   if(app.profile)value.prepared=System.nanoTime();
   while(token==generation&&!stopped&&!queued.offer(value,50,TimeUnit.MILLISECONDS)){}
  }catch(InterruptedException ignored){Thread.currentThread().interrupt();}
  catch(RuntimeException e){if(!stopped&&token==generation)failure=e;}
 }
 int buffer(int type,ByteBuffer data){
  int[] id=new int[1];glGenBuffers(1,id,0);glBindBuffer(type,id[0]);glBufferData(type,data.remaining(),data,GL_STATIC_DRAW);return id[0];
 }
 // Runs only on the loader. Newly created storage is never drawn until complete.
 void stageBuffers(Mesh m){
  long start=System.nanoTime();int bytes=0,maskBytes=0;
  for(Map.Entry<String,Transfer> e:m.images.entrySet()){
   Transfer t=e.getValue();
   boolean mask=m.masks.contains(e.getKey());
   if(mask){
    maskBytes+=t.payload;
    // Diagnostic only. Leave the pixels with the queued mesh. The normal
    // budgeted consumer already handles row slicing and ownership.
    if(splitMasks)continue;
   }
   if(!mask&&known.contains(e.getKey()))continue;
   int[] ids=new int[1];Stage.genTextures(1,ids,0);
   t.id=ids[0];Stage.bind2D(t.id);
   glTexStorage2D(GL_TEXTURE_2D,t.levels,t.format(),t.w,t.h);
   glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,t.levels==1?GL_LINEAR:GL_LINEAR_MIPMAP_LINEAR);
   if(mask){
    if(t.compressed)glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_SWIZZLE_B,GL_ALPHA);
    glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_WRAP_S,GL_CLAMP_TO_EDGE);
    glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_WRAP_T,GL_CLAMP_TO_EDGE);
   }
   while(t.level<t.levels){
    int amount=t.uploadRows(t.h);
    t.bytes.position(t.bytes.position()+amount);bytes+=amount;
    t.w=Math.max(1,t.w/2);t.h=Math.max(1,t.h/2);t.level++;
   }
  }
  long afterTextures=app.profile?System.nanoTime():0;
  if(m.vertexData!=null){
   bytes+=m.vertexData.remaining()+m.indexData.remaining();
   m.vertexBuffer=buffer(GL_ARRAY_BUFFER,m.vertexData);
   m.indexBuffer=buffer(GL_ELEMENT_ARRAY_BUFFER,m.indexData);
  }
  for(Part p:m.parts)if(p.vertices!=null){
   bytes+=p.vertices.remaining()+p.indices.remaining();
   p.vbo=buffer(GL_ARRAY_BUFFER,p.vertices);p.ibo=buffer(GL_ELEMENT_ARRAY_BUFFER,p.indices);
  }
  glBindBuffer(GL_ARRAY_BUFFER,0);glBindBuffer(GL_ELEMENT_ARRAY_BUFFER,0);Stage.bind2D(0);
  // The loader owns this sync. Do not publish an object until its producer
  // context has finished. Even a zero-timeout GL call can contend for a driver lock.
  long afterGeometry=app.profile?System.nanoTime():0;
  long fence=glFenceSync(GL_SYNC_GPU_COMMANDS_COMPLETE,0);
  glFlush();
  int err=glGetError();
  long beforeWait=System.nanoTime();
  int status=GL_WAIT_FAILED;
  if(err==GL_NO_ERROR&&fence!=0){
   do{
    status=glClientWaitSync(fence,0,5000000L);
   }while(status==GL_TIMEOUT_EXPIRED&&generation==m.token&&!stopped&&
      System.nanoTime()-beforeWait<3000000000L);
  }
  if(fence!=0)glDeleteSync(fence);
  if(status!=GL_ALREADY_SIGNALED&&status!=GL_CONDITION_SATISFIED){
   for(Transfer t:m.images.values())if(t.id!=0)Stage.deleteTextures(1,new int[]{t.id},0);
   glDeleteBuffers(2,new int[]{m.vertexBuffer,m.indexBuffer},0);
   for(Part p:m.parts)glDeleteBuffers(2,new int[]{p.vbo,p.ibo},0);
   if(!stopped&&m.token==generation)transferFailure(m,err==GL_NO_ERROR?status:err);
   return;
  }
  m.vertexData=m.indexData=null;
  for(Part p:m.parts)p.vertices=p.indices=null;
  for(Transfer t:m.images.values())if(t.id!=0)t.bytes=null;
  m.staged=true;
  if(app.profile){
   m.fenceNs=System.nanoTime()-beforeWait;
   if(maskBytes>0)Log.i("Dhara","SPLIT_MASK "+splitMasks+" "+m.name+" "+maskBytes+" "+(afterTextures-start)/1000+" "+(afterGeometry-afterTextures)/1000+" "+(beforeWait-afterGeometry)/1000+" "+m.fenceNs/1000);
  }
  if(app.profile)Log.i("Dhara","WORKER "+m.name+" us="+(System.nanoTime()-start)/1000+" bytes="+bytes+" fenceUs="+(System.nanoTime()-beforeWait)/1000);
 }
 void transferFailure(Mesh m,int err){
  localOnly=true;
  Log.w("Dhara","Transfer fallback "+m.name+" "+err);
  Mesh clean=read(m.name);
  m.parts=clean.parts;m.images.clear();m.images.putAll(clean.images);
  m.vertexBuffer=m.indexBuffer=0;m.vertexData=clean.vertexData;m.indexData=clean.indexData;
 }
 int palette;
 // No draw references a partially uploaded resource. A long driver call
 // can exceed the time budget, but no further work is submitted that frame.
 boolean budget(long start){
  return uploadBytes>=(ready==null?12582912:2097152)||System.nanoTime()-start>(ready==null?10000000L:2200000L);
 }
 // Local fallback only. Keep offsets and publication atomic across frames.
 int cellSlice(int target,int id,ByteBuffer data){
  if(ready==null&&id==0){
   uploadBytes+=data.remaining();
   int complete=buffer(target,data);data.position(data.limit());return complete;
  }
  if(id==0){
   glGenBuffers(1,vaoScratch,0);id=vaoScratch[0];glBindBuffer(target,id);
   glBufferData(target,data.limit(),null,GL_STATIC_DRAW);
  }else glBindBuffer(target,id);
  int size=Math.min(data.remaining(),262144);
  if(app.profile&&data.position()==0)Log.i("Dhara","CELL_SLICE "+size+"/"+data.limit());
  glBufferSubData(target,data.position(),size,data);
  data.position(data.position()+size);uploadBytes+=size;
  return id;
 }
 long diagnosticUs;
 boolean upload(Mesh m,long start){
  diagnosticUs=0;
  Iterator<Map.Entry<String,Transfer>> it=m.images.entrySet().iterator();
  while(it.hasNext()){
   Map.Entry<String,Transfer> entry=it.next();
   String key=entry.getKey();Transfer t=entry.getValue();
   if(images.containsKey(key)){
    if(t.id!=0)Stage.deleteTextures(1,new int[]{t.id},0);
    it.remove();continue;
   }
   if(t.id==0){
    int[] id=new int[1];Stage.genTextures(1,id,0);t.id=id[0];Stage.bind2D(t.id);
    if(t.compressed&&m.masks.contains(key))glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_SWIZZLE_B,GL_ALPHA);
    glTexStorage2D(GL_TEXTURE_2D,t.levels,t.format(),t.w,t.h);
    glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,t.levels==1?GL_LINEAR:GL_LINEAR_MIPMAP_LINEAR);
   }else if(t.level<t.levels)Stage.bind2D(t.id);
   while(t.level<t.levels){
    int rows=t.h-t.row;
    if(ready!=null)rows=Math.min(rows,Math.max(1,131072/(t.w*4)));
    if(t.compressed&&rows<t.h-t.row)rows=Math.max(4,rows&~3);
    int offset=t.bytes.position();
    int size=t.uploadRows(rows);
    if(app.profile)textureBytes+=size;
    t.bytes.position(offset+size);uploadBytes+=size;t.row+=rows;
    if(t.row==t.h){t.w=Math.max(1,t.w/2);t.h=Math.max(1,t.h/2);t.level++;t.row=0;}
    if(budget(start))return false;
   }
   Image image=new Image();image.id=t.id;
   image.payload=t.payload;
   residentTextures+=image.payload;images.put(key,image);known.add(key);it.remove();
  }
  if(m.vertexData!=null){
   m.vertexBuffer=cellSlice(GL_ARRAY_BUFFER,m.vertexBuffer,m.vertexData);
   if(m.vertexData.hasRemaining())return false;
   m.vertexData=null;
   if(budget(start))return false;
  }
  if(m.indexData!=null){
   m.indexBuffer=cellSlice(GL_ELEMENT_ARRAY_BUFFER,m.indexBuffer,m.indexData);
   if(m.indexData.hasRemaining())return false;
   m.indexData=null;
   if(budget(start))return false;
  }
  while(m.part<m.parts.length){
   Part p=m.parts[m.part++];
   if(m.staged&&p.vbo!=0){/* private prop buffers */}else if(p.vertices==null){p.vbo=m.vertexBuffer;p.ibo=m.indexBuffer;}else{
   uploadBytes+=p.vertices.remaining()+p.indices.remaining();
   p.vbo=buffer(GL_ARRAY_BUFFER,p.vertices);p.ibo=buffer(GL_ELEMENT_ARRAY_BUFFER,p.indices);p.vertices=p.indices=null;}
   Image t=images.get(p.texture);if(t.dormant){idleBytes-=t.payload;t.dormant=false;}t.refs++;if(p.kind==2)m.maskBytes+=t.payload;
   if(p.kind==4){Stage.bind2D(t.id);glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_WRAP_T,GL_CLAMP_TO_EDGE);}
   if(p.kind==2&&(!m.staged||splitMasks)){
    Stage.bind2D(t.id);
    glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_WRAP_S,GL_CLAMP_TO_EDGE);glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_WRAP_T,GL_CLAMP_TO_EDGE);
   }
   if(budget(start))return false;
  }
  if(app.profile&&m.compact&&m.prepared!=0)
  {
   long traceStart=System.nanoTime();
   long dispatch=m.dispatched==0?m.reading:m.dispatched;
   if(m.name.equals(warming))warming=null;
   final boolean trace=survey.trace;
   final long timestamp=System.nanoTime();
   cellLogs.execute(()->{
   if(trace)Log.i("Dhara","RESIDENT "+m.name+" "+timestamp);
   Log.i("Dhara","CELL_PHASE "+m.name+" "+m.requested+" "+dispatch+" "+m.reading+" "+m.decoded+" "+m.staging+" "+m.prepared);
   Log.i("Dhara","CELL_SPLIT "+m.name+" "+(dispatch-m.requested)/1000+" "+(m.reading-dispatch)/1000+" "+(m.loaded-m.reading)/1000+" "+m.textureNs/1000+" "+(m.decoded-m.loaded-m.textureNs)/1000+" "+(m.staging-m.decoded)/1000+" "+(m.prepared-m.staging-m.fenceNs)/1000+" "+m.fenceNs/1000);
   Log.i("Dhara","CELL_WAIT "+m.name+" readyUs="+(m.prepared-m.requested)/1000+" queueToUseUs="+(timestamp-m.prepared)/1000);
   });
   diagnosticUs=(System.nanoTime()-traceStart)/1000;
  }
  if(m.compact)maxChunk=Math.max(maxChunk,System.nanoTime()-m.requested);
  residentGeometry+=m.payload;
  meshes.put(m.name,m);loading.remove(m.name);return true;
 }
 final int[] transientDepth={0x1801}; // GL_DEPTH on the Android window surface
 final int[] vaoScratch=new int[1];
 void drop(Mesh m){
  residentGeometry-=m.payload;
  for(Part p:m.parts)if(p.vao!=0){
   vaoScratch[0]=p.vao;glDeleteVertexArrays(1,vaoScratch,0);
  }
  if(m.vertexBuffer!=0)glDeleteBuffers(2,new int[]{m.vertexBuffer,m.indexBuffer},0);
  for(Part p:m.parts){
   Image t=images.get(p.texture);
   if(--t.refs==0){
    if(p.kind!=2){
     // Only actual released part textures enter this cache. Terrain
     // layers, lookup tables and relief live outside part reference counts.
     t.dormant=true;idleBytes+=t.payload;continue;
    }
    Stage.deleteTextures(1,new int[]{t.id},0);residentTextures-=t.payload;images.remove(p.texture);known.remove(p.texture);
   }
  }
 }
 // Retain the geometry transform (including skin and instance layout)
 // when a driver rejects a fragment variant. Keep fallback IDs distinct.
 Program resilient(String label,boolean skin,boolean terrain,boolean solid,boolean group,String variant){
  try{
   boolean inject=faultTest&&(terrain||variant==RIVER);
   return new Program(skin,terrain,solid,group,inject?"#error injected":variant);
  }catch(IllegalStateException bad){
   Log.w("Dhara","RECOVER program "+label);
   String safe=terrain?
    "uniform sampler2D grass;void main(){result=vec4(texture(grass,world.xz*.16).rgb*color.rgb,1.);}":
    variant==RIVER?"void main(){result=vec4(.19,.38,.41,1.);}":
    "void main(){vec4 a=texture(tex,st);if(kind==1&&a.a<.38)discard;result=a*color*vec4(dye,1.);}";
   return new Program(skin,false,false,group,safe);
  }
 }
 long idleBytes;
 // A worker may omit texels already present in known. Retire shared
 // names only at a quiescent boundary before issuing more requests.
 void trimTextures(boolean pressure,boolean materials){
  if(!loading.isEmpty()||pending!=null||!queued.isEmpty())return;
  boolean releaseDetails=pressure&&!materials&&meshes.containsKey("fortSurface");
  if(idleBytes<=(pressure?0:8388608)&&!releaseDetails)return;
  int removed=0;
  for(Iterator<Map.Entry<String,Image>> it=images.entrySet().iterator();it.hasNext();){
   Map.Entry<String,Image> entry=it.next();
   String key=entry.getKey();Image t=entry.getValue();
   boolean detail=releaseDetails&&(key.equals("fortSurface")||key.startsWith("relief-"));
   if(t.refs!=0||(!detail&&(!t.dormant||removed>=2)))continue;
   if(t.dormant){idleBytes-=t.payload;removed++;}
   vaoScratch[0]=t.id;Stage.deleteTextures(1,vaoScratch,0);
   residentTextures-=t.payload;known.remove(key);it.remove();
  }
  if(releaseDetails){meshes.remove("fortSurface");boundDetail=0;cacheValid=false;}
  if(app.profile)Log.i("Dhara","TRIM textures "+removed+" idle "+idleBytes+" detail "+releaseDetails);
 }
 boolean recoveryShown;
 void reportFailure(RuntimeException problem){
  if(recoveryShown||stopped)return;
  recoveryShown=true;
  Log.e("Dhara","Renderer recovery exhausted",problem);
  app.runOnUiThread(()->{
   if(app.isFinishing()||app.isDestroyed())return;
   new android.app.AlertDialog.Builder(app).setTitle("Scene unavailable")
    .setMessage("Could not load the scene. Retry from the lobby or close the game. Saved preferences will be kept.")
    .setCancelable(false).setPositiveButton("Retry",(dialog,which)->app.recreate())
    .setNegativeButton("Close",(dialog,which)->app.finish()).show();
  });
 }
 public void onSurfaceCreated(GL10 gl,EGLConfig cfg){
  if(recoveryShown)return;
  try{initializeScene();}catch(IllegalStateException problem){reportFailure(problem);}
 }
 void initializeScene(){
  oldFacade=app.profile&&app.getIntent().getBooleanExtra("oldFacade",false);survey=new SurveyCover(this);coverTest=app.profile&&app.getIntent().getBooleanExtra("coverTest",false);
  faultTest=app.profile&&app.getIntent().getBooleanExtra("testrecover",false);
  injectMask.set(faultTest);failure=null;
  river=resilient("river",false,false,false,false,RIVER);optics=new Optics(this);reflected=null;
  if(stopped)return;
  TransferContext old=transfer;
  if(old!=null)io.execute(old::close);
  transfer=new TransferContext();
  terrainBlocks=!(app.profile&&app.getIntent().getBooleanExtra("rawTerrain",false))&&blockSupport();
  rivalBlocks=terrainBlocks&&!(app.profile&&app.getIntent().getBooleanExtra("rawRival",false));
  weightBlocks=terrainBlocks&&app.profile&&app.getIntent().getBooleanExtra("packedWeights",false);
  if(app.profile)Log.i("Dhara","WEIGHT_ETC "+weightBlocks);
  if(app.profile)Log.i("Dhara","TERRAIN_ETC "+terrainBlocks);
  splitMasks=app.profile&&app.getIntent().getBooleanExtra("splitMasks",false);
  localOnly=app.profile&&app.getIntent().getBooleanExtra("localTransfers",false);
  idleBytes=residentTextures=residentGeometry=0;backdrop=0;copyProgram=0;cacheValid=false;generation++;pending=null;known.clear();queued.clear();loading.clear();warming=null;images.clear();meshes.clear();ready=null;active=null;
  clothProgram=null;clothFailed=packSeen=quiltSeen=false;
  plateProgram=null;plateFailed=app.profile&&app.getIntent().getBooleanExtra("plainVest",false);
  earth=water=stone=groupStone=null;surfaceFailed=mirrorFailed=premiumFrame=false;
  halo=resilient("halo",false,false,false,false,HALO);
  // A separate program confines screen-door work to transitioning overlays.
  String dissolve=SURFACE.replace("void main(){",
    "void main(){if(fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))>=tile.x*(tile.y>0.?smoothstep(tile.y-.64,tile.y+.12,1./gl_FragCoord.w):1.))discard;");
  transition=resilient("transition",false,false,false,false,dissolve);
  groupFade=resilient("groupFade",false,false,false,true,dissolve);
  grouped=resilient("grouped",false,false,false,true,null);
  crownProgram=resilient("crownProgram",false,false,false,false,CROWN);
  nearLocation=crownProgram.loc("nearTrees");
  try{
   glideCrown=new Program(false,false,false,false,GLIDE_CROWN);
   glideNear=glideCrown.loc("nearTrees");glideLens=glideCrown.loc("lens");
  }catch(IllegalStateException unavailable){glideCrown=null;Log.w("Dhara","Glide cutout fallback");}
  opaque=resilient("opaque",false,false,true,false,null);basic=resilient("basic",false,false,false,false,null);actor=resilient("actor",true,false,false,false,null);skinSolid=resilient("skinSolid",true,false,true,false,null);land=resilient("land",false,true,false,false,null);
  reuseState=!(app.profile&&app.getIntent().getBooleanExtra("legacyInputs",false));
  horizon=basic;
  // Depth is already populated. The sky never needs the cutout discard.
  if(app.profile&&!app.getIntent().getBooleanExtra("legacySky",true)){
   try{horizon=new Program(false,false,false,false,"void main(){result=texture(tex,st);}");}
   catch(IllegalStateException failure){Log.w("Dhara","RECOVER sky using basic");}
  }
  int[] id=new int[1];glGenBuffers(1,id,0);palette=id[0];glBindBuffer(GL_UNIFORM_BUFFER,palette);glBufferData(GL_UNIFORM_BUFFER,3840,null,GL_DYNAMIC_DRAW);glBindBufferBase(GL_UNIFORM_BUFFER,0,palette);
  glEnable(GL_DEPTH_TEST);glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA);
  glClearColor(.76f,.82f,.86f,1);
  for(int i=0;i<4;i++)glEnableVertexAttribArray(i);
  Log.i("Dhara","GLES "+glGetString(GL_VERSION));
 }
 // Cache the opaque district and alpha-tested canopy only during an exact
 // camera hold. Restore its depth too, so moving actors can pass behind walls.
 // Any change of projection, view, tile or surface forces a new render.
 int backdrop,copyProgram,width,height,still,cachedTile=-1;
 int[] layers=new int[2];
 float[] lastView=new float[16];float lastFov;
 boolean cacheValid,unsupported,lastSurface;
 void disposeBackdrop(){
  cacheValid=false;still=0;
  if(backdrop!=0){Stage.deleteTextures(2,layers,0);glDeleteFramebuffers(1,new int[]{backdrop},0);backdrop=0;}
 }
 void initBackdrop(){
  if(unsupported||backdrop!=0)return;
  int[] id=new int[1];glGenFramebuffers(1,id,0);backdrop=id[0];
  glBindFramebuffer(GL_FRAMEBUFFER,backdrop);Stage.genTextures(2,layers,0);
  for(int i=0;i<2;i++){
   Stage.bind2D(layers[i]);glTexStorage2D(GL_TEXTURE_2D,1,i==0?GL_RGBA8:GL_DEPTH_COMPONENT24,width,height);
   glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_NEAREST);
   glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MAG_FILTER,GL_NEAREST);
   glFramebufferTexture2D(GL_FRAMEBUFFER,i==0?GL_COLOR_ATTACHMENT0:GL_DEPTH_ATTACHMENT,GL_TEXTURE_2D,layers[i],0);
  }
  unsupported=glCheckFramebufferStatus(GL_FRAMEBUFFER)!=GL_FRAMEBUFFER_COMPLETE;
  glBindFramebuffer(GL_FRAMEBUFFER,0);
  if(unsupported){disposeBackdrop();return;}
  if(copyProgram!=0)return;
  copyProgram=glCreateProgram();
  glAttachShader(copyProgram,shader(GL_VERTEX_SHADER,"void main(){gl_Position=vec4(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.,0.,1.);}"));
  glAttachShader(copyProgram,shader(GL_FRAGMENT_SHADER,"precision highp float;uniform highp sampler2D rgba,depthMap;out vec4 pixel;void main(){ivec2 p=ivec2(gl_FragCoord.xy);pixel=texelFetch(rgba,p,0);gl_FragDepth=texelFetch(depthMap,p,0).r;}"));
  glLinkProgram(copyProgram);glGetProgramiv(copyProgram,GL_LINK_STATUS,id,0);
  if(id[0]==0){unsupported=true;disposeBackdrop();return;}
  glUseProgram(copyProgram);glUniform1i(glGetUniformLocation(copyProgram,"depthMap"),1);
 }
 void restore(){
  glBindFramebuffer(GL_FRAMEBUFFER,0);glUseProgram(copyProgram);
  glActiveTexture(GL_TEXTURE1);Stage.bind2D(layers[1]);
  glActiveTexture(GL_TEXTURE0);Stage.bind2D(layers[0]);
  glDepthFunc(GL_ALWAYS);glDrawArrays(GL_TRIANGLES,0,3);draws++;triangles++;
  glDepthFunc(GL_LESS);active=null;
 }
 float aspect;
 public void onSurfaceChanged(GL10 gl,int w,int h){disposeBackdrop();width=w;height=h;glViewport(0,0,w,h);aspect=w/(float)h;Log.i("Dhara","VIEW "+w+"x"+h);}
 final FloatBuffer pose=ByteBuffer.allocateDirect(3840).order(ByteOrder.nativeOrder()).asFloatBuffer();
 final float[] model=new float[16],projection=new float[16],vp=new float[16];
 // Slot 80 crossfades the ridden animal independently of its rider.
 final float[][] outgoing=new float[81][960];
 final float[][] previous=new float[81][960];
 // Upper-body clips can stay active across idle, walk and run. Keep their
 // event clock and hand sockets independent of lower-body changes.
 final Clip[] lastLegs=new Clip[81];
 final float[] legProgress=new float[81];
 final float[][] legSource=new float[81][144];
 final int[] lastBones=new int[81];final String[] lastClip=new String[81];final float[] fade=new float[81];
 int draws,triangles;long submitNs;float dt;
 void animate(Mesh m,Rig.Draw d){
  Clip c=m.clips.get(d.clip);if(c==null)throw new IllegalStateException(m.name+" "+d.clip);
  float t=(d.phase-(float)Math.floor(d.phase))*(c.frames-1);int stride=m.bones*12;
  int a=Math.min((int)t,c.frames-2);float u=t-a;int start=a*stride;
  Clip legs=d.legs>=0?m.clips.get(d.diagonal>0?(d.walkLegs?"RightWalk":"RightRun"):
   d.diagonal<0?(d.walkLegs?"LeftWalk":"LeftRun"):d.sideLegs?"SideStep":d.walkLegs?"Walk":"Run"):null;
  float l=legs==null?0:(d.legs-(float)Math.floor(d.legs))*(legs.frames-1);
  int aLeg=(int)l;float fLeg=l-aLeg;
  pose.clear();float mix=1,legMix=1;
  if(d.index>=0){
   if(lastBones[d.index]!=m.bones){lastBones[d.index]=m.bones;lastClip[d.index]=null;}
   int slot=d.index;
   if(lastClip[slot]!=d.clip){
    if(lastClip[slot]!=null)System.arraycopy(previous[slot],0,outgoing[slot],0,stride);
    legProgress[slot]=1;
    fade[slot]=lastClip[slot]==null?1:0;lastClip[slot]=d.clip;
   }else if(m.bones==80&&legs!=lastLegs[slot]){
    System.arraycopy(previous[slot],12,legSource[slot],0,144);
    legProgress[slot]=0;
   }
   lastLegs[slot]=legs;
   if(legProgress[slot]<1){
    float r=legProgress[slot]=Math.min(1,legProgress[slot]+dt/.14f);
    legMix=r*r*(3-2*r);
   }
   float duration=d.clip.equals("Idle")?.21f:d.clip.equals("Walk")||d.clip.equals("Run")?.16f:.102f;
   float q=fade[slot]=Math.min(1,fade[slot]+dt/duration);
   mix=q*q*(3-2*q);
  }
  for(int i=0;i<stride;i++){
   float v=c.keys[start+i]*(1-u)+c.keys[start+i+stride]*u;
   if(legs!=null&&i>=12&&i<156){
    int k=aLeg*stride+i;float step=legs.keys[k]*(1-fLeg)+legs.keys[k+stride]*fLeg;
    v=d.clip.equals("Crouch")?v*.56f+step*.44f:step;
   }
   if(legMix<1&&i>=12&&i<156){
    // The captured pose includes any unfinished full-body fade already.
    v=previous[d.index][i]=v*legMix+legSource[d.index][i-12]*(1-legMix);
   }else if(d.index>=0){v=previous[d.index][i]=v*mix+outgoing[d.index][i]*(1-mix);}
   pose.put(v);
  }
  // Rotate the planted ankle back against the avatar heading. Return
  // during the airborne half cycle. Only the main character pays this cost.
  if(m.bones==80&&d.index==0&&d.turnWeight>.002f){
   for(int j=6;j<=12;j+=6){
    float phase=(d.turnCycle+(j==6?0:.5f))%1;
    float angle=Pivot.turn(phase)*d.turnWeight;
    float lift=Pivot.lift(phase)*d.turnWeight;
    for(int q=0;q<4;q++){
     float f=1-q*.25f,cosine=(float)Math.cos(angle*f),s=(float)Math.sin(angle*f);
     int k=12*(j-q);
     for(int col=k;col<k+4;col++){
      float x=pose.get(col),z=pose.get(col+8);
      pose.put(col,cosine*x+s*z);pose.put(col+8,cosine*z-s*x);
     }
     pose.put(k+7,pose.get(k+7)+lift*f);
    }
   }
  }
  // Move each ankle toward the sampled ground plane and taper the offset
  // through the split shin. The bind-space ankle centres are in metres.
  if(m.bones==80&&(d.sx!=0||d.sz!=0)){
   for(int j=6;j<=12;j+=6){
    int k=j*12;float x=j==6?.194f:-.194f;
    float ax=x*pose.get(k)+.087f*pose.get(k+1)+.014f*pose.get(k+2)+pose.get(k+3);
    float az=x*pose.get(k+8)+.087f*pose.get(k+9)+.014f*pose.get(k+10)+pose.get(k+11);
    float limit=d.sx*d.sx+d.sz*d.sz>.5f?.155f:.105f;
    float offset=Math.max(-limit,Math.min(limit,d.sx*(model[0]*ax+model[8]*az)+d.sz*(model[2]*ax+model[10]*az)));
    for(int q=0;q<4;q++){
     int at=k+7-12*q;pose.put(at,pose.get(at)+offset*(1-q*.25f));
    }
   }
  }
  pose.flip();
  long uploadStart=app.profile?System.nanoTime():0;
  glBindBuffer(GL_UNIFORM_BUFFER,palette);glBufferSubData(GL_UNIFORM_BUFFER,0,stride*4,pose);
  if(app.profile){paletteNs+=System.nanoTime()-uploadStart;paletteCount++;}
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
 // Match apparel.bag's actual spine weights and the displayed (blended) pose.
 // Recompute only while drawing the hero. No previous-frame world offsets.
 final float[] bagPose=new float[16],rack=new float[16];
 boolean rackReady;
 // Copy the last displayed attachment, including skin crossfade and recoil.
 // The released presentation mesh is centred. Both share the same source UVs.
 final float[] releasePose=new float[16];
 long lastHeld;
 boolean lastRing;
 void rememberArrow(boolean ring){
  lastRing=ring;
  Matrix.setIdentityM(bagPose,0);
  for(int r=0;r<3;r++)for(int c=0;c<4;c++)bagPose[4*c+r]=previous[0][(ring?78:79)*12+4*r+c];
  Matrix.multiplyMM(releasePose,0,model,0,bagPose,0);
  if(!ring)Matrix.translateM(releasePose,0,0,.3675f,0);
  lastHeld=System.nanoTime();
 }
 void rackPose(){
  float[] v=previous[0];
  Matrix.setIdentityM(bagPose,0);
  for(int row=0;row<3;row++)for(int col=0;col<4;col++){
   int k=4*row+col;
   bagPose[4*col+row]=.81f*v[192+k]+.19f*v[180+k];
  }
  Matrix.multiplyMM(rack,0,model,0,bagPose,0);rackReady=true;
 }
 final float[] dynamicBounds=new float[6];
 boolean hidden(Rig.Draw d){
  if(d.missile||d.index==0||d.name.equals("shade"))return false;
  float pad=(d.name.startsWith("Park")||d.clip!=null&&(d.index<0||d.index==80))?9:d.name.equals("Pushpak")||d.name.equals("Silk")?32:4;
  if(d.name.equals("prop18"))pad=5.7f;else if(d.name.equals("prop10"))pad=4.4f;
  pad*=Math.max(1,d.scale);
  float below=-pad,above=pad;
  if(d.clip==null&&d.roll==0&&d.carry==0&&d.inflation==1&&d.scale>0){
   Mesh rigid=meshes.get(d.name);
   if(rigid!=null&&rigid.bones==0&&rigid.radius>0){
    pad=d.scale*rigid.radius+.08f;
    below=d.scale*rigid.lower-.08f;above=d.scale*rigid.upper+.08f;
   }
  }
  dynamicBounds[0]=d.x-pad;dynamicBounds[1]=d.y+below;dynamicBounds[2]=-d.z-pad;
  dynamicBounds[3]=d.x+pad;dynamicBounds[4]=d.y+above;dynamicBounds[5]=-d.z+pad;
  return outside(dynamicBounds);
 }
 final float[] skyMatrix=new float[16];
 void draw(Mesh m,Rig.Draw d,boolean foliage){draw(m,d,foliage,false);}
 void draw(Mesh m,Rig.Draw d,boolean foliage,boolean terrain){
  Matrix.setIdentityM(model,0);
  if(d!=null){
   Matrix.translateM(model,0,d.x,d.y,-d.z);Matrix.rotateM(model,0,-d.yaw*57.29578f,0,1,0);Matrix.scaleM(model,0,d.scale,d.scale,d.scale);
   if(d.name.equals("shade")){model[1]=d.sx;model[9]=d.sz;}
   if(d.inflation<1||d.roll!=0&&d.name.equals("Silk")){
    // Pivot at the harness. Keep the canopy above the avatar during deployment.
    Matrix.translateM(model,0,0,1.34f,0);
    Matrix.rotateM(model,0,d.roll,0,0,1);
    float width=.14f+.86f*d.inflation;
    Matrix.scaleM(model,0,width,.47f+.53f*d.inflation,width);
    Matrix.translateM(model,0,0,-1.34f,0);
   }else if(d.roll!=0)Matrix.rotateM(model,0,d.roll,0,0,1);
   if(d.carry!=0){
    if(!rackReady)return;
    System.arraycopy(rack,0,model,0,16);
    boolean bow=d.name.equals("gear3"),bell=d.name.equals("gear2");
    Matrix.translateM(model,0,-.164f*d.carry,bow?1.17f:.96f,-.225f);
    Matrix.rotateM(model,0,(bow?10:bell?13:5)*d.carry,0,0,1);
    if(bow&&d.carry>0)Matrix.rotateM(model,0,180,0,1,0);
   }
   if(d.missile&&d.name.equals("gear9")){
    Matrix.rotateM(model,0,720*d.phase,0,0,1);
    Matrix.translateM(model,0,0,-.197f,0);
   }else if(d.missile)Matrix.rotateM(model,0,-90+27*(1-2*d.phase),1,0,0);
   if(d.localArrow&&lastRing==d.name.equals("gear9")&&d.phase<.4f&&lastHeld!=0&&System.nanoTime()-lastHeld<350000000L){
    float t=d.phase/.4f;t=t*t*(3-2*t);
    // Do not blend opposed spin bases through zero scale. Carry translation
    // only for the radial effect, retaining a rigid, readable silhouette.
    for(int i=lastRing?12:0;i<16;i++)model[i]=releasePose[i]+(model[i]-releasePose[i])*t;
   }
   if(d.index>=0&&d.flash>0){
    float pulse=(float)Math.sin(d.flash*Math.PI)*d.recoil;
    Matrix.rotateM(model,0,-10*pulse,1,0,.3f);
   }
   if(heroPass!=2&&m.bones!=0&&!(app.profile&&app.probe==7)){
    long before=app.profile?System.nanoTime():0;
    animate(m,d);
    if(app.profile)animationNs+=System.nanoTime()-before;
   }
   if(d.index==0&&m.bones==80&&heroPass!=2){rackPose();if(d.heldArrow||d.item==9)rememberArrow(d.item==9);}
  }
  long serial=d==null&&copies==1?0:++drawSerial;
  int firstPart=m.boundaries==null?0:m.boundaries[gapTile];
  int lastPart=m.boundaries==null?m.parts.length:m.boundaries[gapTile+1];
  for(int pi=firstPart;pi<lastPart;pi++){
   Part p=m.parts[pi];
   if(d==null&&(terrain!=(p.kind==2)||foliage!=(p.kind==1)||p.kind!=4&&outside(p.box)))continue;
   if(m.boundaries!=null){
    if(p.kind!=9&&distantProxy(p.box)){proxySkipped++;continue;}
    proxyCalls++;proxyFaces+=p.count/3;
   }
   if(d!=null&&p.flag==102){if(!d.armor)continue;}
   else if(d!=null&&p.flag>=100){
    if(p.flag!=(d.index>0&&(d.index&1)==1?101:100))continue;
   }else if(d!=null&&p.flag!=0&&(p.flag==5?!d.heldArrow:d.item!=p.flag-1))continue;
   if(heroPass==1&&p.kind!=0||heroPass==2&&p.kind==0)continue;
   boolean premium=premiumFrame;
   if(reflecting&&p.kind!=0&&p.kind!=9)continue;
   Image relief=premium&&!reflecting?(p.kind==9?images.get("fortSurface"):
    p.relief!=null&&!oldFacade?images.get(p.relief):null):null;
   if(m.bones>0&&(clothProgram==null||d==null||d.index>0&&d.index!=80))relief=null;
   if(relief!=null&&boundDetail!=relief.id){
    glActiveTexture(GL_TEXTURE6);Stage.bind2D(relief.id);glActiveTexture(GL_TEXTURE0);
    boundDetail=relief.id;
   }
   // Mounted sightline only. Fade leaf cutouts nearer than the rider,
   // including branches crossing the boom, leaving solid architecture untouched.
   float leaf=d!=null&&d.tree>=0?current.leafDepth:0;
   Program use=p.kind==4?horizon:p.kind==1&&p.flag==26&&m.boundaries==null?crownProgram:d!=null&&(d.coverage<1||leaf>0)?(copies>1?groupFade:transition):reflecting?reflected:relief!=null?(m.bones>0?clothProgram:copies>1?groupStone:stone):p.kind==9?opaque:p.kind==8?halo:p.kind==7&&premium&&app.probe!=16?water:p.kind==7&&app.probe!=16?river:p.kind==2&&premium?earth:copies>1?grouped:m.bones>0?(p.kind==0?skinSolid:actor):p.kind==2?land:p.kind==0?opaque:basic;
   if(app.profile&&use==clothProgram){
    boolean pack=m.name.equals("travel")||m.name.equals("courier");
    if(pack?!packSeen:!quiltSeen){
     Log.i("Dhara","CLOTH_DETAIL "+m.name);
     if(pack)packSeen=true;else quiltSeen=true;
    }
   }
   if(use==crownProgram&&current.glideDepth>.05f&&glideCrown!=null)use=glideCrown;
   if(use==skinSolid&&premium&&plateProgram!=null&&(p.flag==102||p.flag==10))use=plateProgram;
   if(use!=active){
    glUseProgram(use.id);active=use;glUniformMatrix4fv(use.projection,1,false,vp,0);
    if(use==water)glUniform2f(use.loc("pixelScale"),mirrorActive?1f/width:0,1f/height);
    if(use==halo)glUniform1f(use.loc("radiance"),(optics.enabled&2)!=0?2.2f:1);
    if(use.eye>=0)glUniform3fv(use.eye,1,inverseCamera,12);
   }
   if(use==glideCrown){glUniform3f(glideLens,width,height,current.glideDepth);glUniform3uiv(glideNear,1,nearTrees,m.treeOffset);}
   if(use==crownProgram)glUniform3uiv(nearLocation,1,nearTrees,m.treeOffset);
   int style=d!=null&&d.index==0?current.style:0;
   if(use==plateProgram)glUniform1f(use.metal,p.flag==102?.82f:.61f);
   float flash=d==null?0:d.flash;
   use.inputs(serial,p.kind,style,flash,p.flag,use==land||use==earth);
   Stage.bind2D(images.get(p.texture).id);
   if(p.vao==0){
    glGenVertexArrays(1,vaoScratch,0);p.vao=vaoScratch[0];
    glBindVertexArray(p.vao);
    for(int a=0;a<(m.bones==0?4:6);a++)glEnableVertexAttribArray(a);
   glBindBuffer(GL_ARRAY_BUFFER,p.vbo);glBindBuffer(GL_ELEMENT_ARRAY_BUFFER,p.ibo);
   int stride=m.compact?32:m.bones==0?48:80;
   glVertexAttribPointer(0,3,GL_FLOAT,false,stride,p.vertexOffset);glVertexAttribPointer(1,2,GL_FLOAT,false,stride,p.vertexOffset+12);
   if(stride==32){
    glVertexAttribPointer(2,4,GL_UNSIGNED_BYTE,true,stride,p.vertexOffset+20);
    glVertexAttribPointer(3,3,GL_SHORT,true,stride,p.vertexOffset+24);
   }else glVertexAttribPointer(2,4,GL_FLOAT,false,stride,p.vertexOffset+20);if(stride!=32)glVertexAttribPointer(3,3,GL_FLOAT,false,stride,p.vertexOffset+36);
   if(m.bones>0){glVertexAttribPointer(4,4,GL_FLOAT,false,stride,p.vertexOffset+48);glVertexAttribPointer(5,4,GL_FLOAT,false,stride,p.vertexOffset+64);}
   }else glBindVertexArray(p.vao);
   if(use==transition||use==groupFade){fading++;glUniform2f(use.tile,d.coverage,leaf);}
   if(p.kind==6)glUniform2f(use.tile,d.item,d.phase);
   if(p.kind==3||p.kind==6||p.kind==5){glEnable(GL_BLEND);glDepthMask(false);}
   if(p.kind==8){glEnable(GL_BLEND);glBlendFunc(GL_SRC_ALPHA,GL_ONE);glDepthMask(false);}
   if(copies>1){
    glDrawElementsInstanced(GL_TRIANGLES,p.count,GL_UNSIGNED_INT,p.indexOffset,copies);
    saved+=copies-1;
   }else glDrawElements(GL_TRIANGLES,p.count,m.compact?GL_UNSIGNED_SHORT:GL_UNSIGNED_INT,p.indexOffset);
   draws++;triangles+=copies*p.count/3;
   if(p.kind==8){glDepthMask(true);glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA);glDisable(GL_BLEND);}
   if(p.kind==3||p.kind==6||p.kind==5){glDepthMask(true);glDisable(GL_BLEND);}
  }
 }
 long paletteNs,animationNs,issueNs,issueCpu,resolveNs;int paletteCount;
 long streamNs,landNs,staticNs,actorsNs,cpuNs,bytes,batches,faces,textureBytes;
 volatile long hudUs,rigUs;
 int copies=1,saved,farCount;
 final boolean[] groupedAt=new boolean[512];
 final float[] placements=new float[24*16];
 void transform(Rig.Draw d,int k){
  Matrix.setIdentityM(placements,k);
  Matrix.translateM(placements,k,d.x,d.y,-d.z);
  Matrix.rotateM(placements,k,-d.yaw*57.29578f,0,1,0);
  Matrix.scaleM(placements,k,d.scale,d.scale,d.scale);
 }
 final Residency ring=new Residency();
 volatile long trimUntil;
 boolean oldFacade;int boundDetail;
 int fading;
 int gapTile,proxyCalls,proxyFaces,proxySkipped;
 // Keep the local architectural fallback through the full near-detail band.
 // Never reject a batch crossing the radius, including tile boundaries.
 boolean distantProxy(float[] box){
  float x=current.hx,z=-current.hz;
  float u=Math.max(0f,Math.max(box[0]-x,x-box[3]));
  float v=Math.max(0f,Math.max(box[2]-z,z-box[5]));
  return u*u+v*v>47*47;
 }
 SurveyCover survey;boolean coverTest;
 int previousTile=-1,missingFrames;
 long residentTextures,residentGeometry,maxChunk;
 long stamp,prev,peak;int frames,warm;
 final Mesh[] region=new Mesh[9];
 public void onDrawFrame(GL10 unused){
  glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT);
  if(recoveryShown)return;
  RuntimeException problem=failure;
  if(problem!=null){reportFailure(problem);return;}
  Rig f=next.getAndSet(null);
  if(f!=null){if(current!=null)spare.offer(current);current=f;}
  if(current==null)return;
  f=current;
  Trial run=app.trial;if(run!=null&&run.phase>0)run.frame(this);
  if(current.source!=lastSource){lastSource=current.source;lastHeld=0;Arrays.fill(lastClip,null);}
  if(restarted){warm=frames=0;stamp=0;restarted=false;}
  long start=System.nanoTime();dt=Math.min(.15f,(start-prev)*1e-9f);prev=start;
  draws=triangles=0;active=null;
  maxChunk=0;int shown=0,rejected=0;
  long cpu=app.profile||run!=null?android.os.Debug.threadCpuTimeNanos():0;
  uploadBytes=0;
  for(int i=0;i<8;i++){
   if(pending==null)pending=queued.poll();
   if(pending==null)break;
   if(pending.token!=generation){pending=null;continue;}
   long cpuStart=app.profile?android.os.Debug.threadCpuTimeNanos():0;
   long before=app.profile?System.nanoTime():0;
   boolean complete=upload(pending,start);
   if(app.profile){
    long cost=(System.nanoTime()-before)/1000;
    if(cost>8000)Log.i("Dhara","STREAM "+pending.name+" us="+cost+" complete="+complete+" staged="+pending.staged+" cpuUs="+((android.os.Debug.threadCpuTimeNanos()-cpuStart)/1000)+" diagnosticUs="+diagnosticUs);
   }
   if(!complete)break;
   pending=null;if(budget(start))break;
  }
  long afterUpload=System.nanoTime();
  peak=Math.max(peak,afterUpload-start);
  if(app.profile){streamNs+=afterUpload-start;bytes+=uploadBytes;}
  int x=f.tile%20,z=f.tile/20;
  // Up to seven warm neighbours only on a diagonal approach. Draw remains 3x3.
  // Shared world textures are already paid for. Count only *extra* cells
  // against the speculative pool, not the atlas or the required draw grid.
  long speculative=0;int extraCells=0;
  ring.move(f.tile,f.hx,f.hz,f.velocityX,f.velocityZ,f.dx,f.dz,
    f.camp||System.nanoTime()<trimUntil);
  int ex=ring.ex,ez=ring.ez;
  if(previousTile!=f.tile){
   if(previousTile!=-1)Log.i("Dhara","CELL_CHANGE cached="+meshes.containsKey(Residency.ids[f.tile]));
   previousTile=f.tile;
  }
  int xmin=Math.max(0,x-1+Math.min(ex,0)),xmax=Math.min(19,x+1+Math.max(ex,0));
  int zmin=Math.max(0,z-1+Math.min(ez,0)),zmax=Math.min(19,z+1+Math.max(ez,0));
  for(Iterator<Mesh> it=meshes.values().iterator();it.hasNext();){
   Mesh m=it.next();if(!Character.isDigit(m.name.charAt(0)))continue;
   int id=Integer.parseInt(m.name);
   if(id%20<xmin||id%20>xmax||id/20<zmin||id/20>zmax){drop(m);it.remove();}
   else if(Math.abs(id%20-x)>1||Math.abs(id/20-z)>1){
    speculative+=m.payload+m.maskBytes;extraCells++;
   }
  }
  trimTextures(System.nanoTime()<trimUntil,f.surfaces);
  prepareMaterials(f.surfaces,f.fx);
  boolean ok=want("ground")!=null;if(premiumFrame)ok&=want("fortSurface")!=null;ok&=want("dawn")!=null;
  ok&=want(Residency.ids[f.tile])!=null;
  String body=f.camp||f.quality==2?"courier":"travel";ok&=want(body)!=null;
  // Even High uses the travel mesh for nearby opponents. Stage it,
  // together with distant skins, before starting the first encounter.
  if(!f.camp&&ready!=f.source){
   if(f.source.flight!=0){ok&=want("Pushpak")!=null;ok&=want("Silk")!=null;}
   ok&=want("travel")!=null;
   ok&=want("prop12")!=null;ok&=want("prop13")!=null;ok&=want("prop14")!=null;
   ok&=want("prop15")!=null;ok&=want("prop16")!=null;
   ok&=want("Glint")!=null;ok&=want("Aura")!=null;ok&=want("Suncrest")!=null;ok&=want("Ward")!=null;ok&=want("gear1")!=null;ok&=want("Ash")!=null;
   for(String bot:Rig.bots)ok&=want(bot)!=null;
   for(String bot:Rig.farBots)ok&=want(bot)!=null;
  }
  Mesh continuity=want("Continuity");ok&=continuity!=null;
  int size=0;survey.count=ring.count=0;
  for(int i=Math.max(0,x-1);i<=Math.min(19,x+1);i++)for(int j=Math.max(0,z-1);j<=Math.min(19,z+1);j++){
   int tile=i+j*20;
   Mesh m=meshes.get(Residency.ids[tile]);
   if(coverTest&&ready==f.source&&!f.camp&&tile==f.tile){
    survey.gaps[survey.count++]=tile;ok=false;
   }else if(m!=null)region[size++]=m;
   else{
    ok=false;survey.gaps[survey.count++]=tile;
    if(!loading.contains(Residency.ids[tile]))
     ring.request(tile,f.hx+f.velocityX*.65f,f.hz+f.velocityZ*.65f,f.dx,f.dz);
   }
  }
  for(int i=0;i<ring.count;i++){
   want(Residency.ids[ring.order[i]],false,ring.count>=4);
  }
  for(int i=0;i<f.count;i++)if(want(f.list[i].name)==null&&f.list[i].clip!=null)ok=false;
  // Warm only a mounted variant already within interaction approach range.
  if(ok&&loading.isEmpty())for(int i=0;i<f.count;i++){
   Rig.Draw d=f.list[i];
   if((d.x-f.hx)*(d.x-f.hx)+(d.z-f.hz)*(d.z-f.hz)>100)continue;
   for(int k=0;k<Rig.rides.length;k++)
    if(d.name.equals(Rig.parked[k]))want(Rig.rides[k]);
  }
  if(app.profile&&ready==f.source&&size<9&&x>0&&x<19&&z>0&&z<19)missingFrames++;
  if(ok&&loading.isEmpty()&&speculative<6L*1024*1024&&(ex!=0||ez!=0)){
   // At most one new speculative request per frame, closest predicted cell first.
   float px=f.hx+f.velocityX*.8f+f.dx*8,pz=f.hz+f.velocityZ*.8f+f.dz*8;
   float best=Float.MAX_VALUE;String candidate=null;
   for(int j=zmin;j<=zmax;j++)for(int i=xmin;i<=xmax;i++){
    String id=Residency.ids[i+20*j];
    if(meshes.containsKey(id)||loading.contains(id))continue;
    float a=i*100-950-px,b=j*100-950-pz,distance=a*a+b*b;
    if(distance<best){best=distance;candidate=id;}
   }
   if(candidate!=null)want(candidate,true);
  }
  if(!meshes.containsKey("ground")||ready==null&&!ok)return;
  survey.poll();
  if(run!=null)run.beginScene(this,survey.count);
  boolean fx=optics.prepare(premiumFrame&&!f.camp&&System.nanoTime()>=trimUntil?(mirrorFailed?f.fx&~Optics.MIRROR:f.fx):0);
  for(int i=0;i<scans.length;i++){glActiveTexture(GL_TEXTURE1+i);Stage.bind2D(images.get(scans[i]).id);}
  boundDetail=0;
  glActiveTexture(GL_TEXTURE0);
  Matrix.perspectiveM(projection,0,f.fov,aspect,.09f,96);
  // Camera inverse translation only, valid for an orthonormal look-at view.
  for(int i=0;i<3;i++)inverseCamera[12+i]=-(f.view[i*4]*f.view[12]+f.view[i*4+1]*f.view[13]+f.view[i*4+2]*f.view[14]);
  if(premiumFrame)Matrix.invertM(inverseCamera,0,f.view,0);
  mirrorActive=false;
  if(fx&&(optics.enabled&Optics.MIRROR)!=0){
   for(int a=-48;a<=48&&!mirrorActive;a+=12)for(int b=-48;b<=48;b+=12)
    if(f.source.b.wet(f.hx+a,f.hz+b)){mirrorActive=true;break;}
   if(mirrorActive){

    glActiveTexture(GL_TEXTURE7);Stage.bind2D(0);glActiveTexture(GL_TEXTURE0);
    optics.target(4);
    Matrix.multiplyMM(vp,0,projection,0,f.view,0);Matrix.scaleM(vp,0,1,-1,1);planes();
    active=null;reflecting=true;
    for(int i=0;i<size;i++)draw(region[i],null,false);
    reflecting=false;active=null;optics.texture(7,4);glActiveTexture(GL_TEXTURE0);
   }
  }
  boolean composite=fx&&optics.enabled!=Optics.MIRROR;
  if(composite)optics.target(0);
  else if(mirrorActive){glBindFramebuffer(GL_FRAMEBUFFER,0);glViewport(0,0,width,height);}
  // Keep the distant crown through the fade and any resource miss. Drop
  // it only when its matching 3D instance will actually draw this frame.
  Matrix.multiplyMM(vp,0,projection,0,f.view,0);planes();
  Arrays.fill(nearTrees,0);
  if(app.probe!=2)for(int j=0;j<f.count;j++){
   Rig.Draw tree=f.list[j];
   if(tree.tree>=0&&tree.coverage==1&&meshes.containsKey(tree.name)&&!hidden(tree))
    nearTrees[tree.tree>>>5]|=1<<(tree.tree&31);
  }
  boolean same=!fx&&ok&&Arrays.equals(nearTrees,priorTrees)&&lastSurface==premiumFrame&&cachedTile==f.tile&&lastFov==f.fov&&Arrays.equals(lastView,f.view);
  if(!same){
   System.arraycopy(nearTrees,0,priorTrees,0,nearTrees.length);
   cacheValid=false;still=0;lastSurface=premiumFrame;cachedTile=f.tile;lastFov=f.fov;
   System.arraycopy(f.view,0,lastView,0,16);
  }else if(++still==4)initBackdrop();
  boolean record=still>=4&&backdrop!=0&&!cacheValid;
  int probe=app.profile&&!f.camp?app.probe:0;
  if(probe>=3&&probe<19){cacheValid=false;record=false;}
  if(record){glBindFramebuffer(GL_FRAMEBUFFER,backdrop);glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT);}
  rackReady=false;int early=-1;
  long scenery=app.profile?System.nanoTime():0;
  if(!cacheValid){
  // Reuse the unchanged player palette across the static scene. The actor
  // covers much of the new lens. Reject hidden terrain before texture sampling.
  if(!record&&!f.camp&&probe!=1&&probe!=8){
   for(int i=0;i<f.count;i++){
    Rig.Draw person=f.list[i];
    if(person.index!=0||person.clip==null)continue;
    Mesh mesh=meshes.get(person.name);
    if(mesh!=null&&mesh.bones>0){
     heroPass=1;draw(mesh,person,false);heroPass=0;early=i;
    }
    break;
   }
  }
  // Submit the current tile first to reject occluded fragments in neighbours.
  for(int i=1;i<size;i++)if(region[i].name.equals(Residency.ids[f.tile])){
   Mesh tmp=region[0];region[0]=region[i];region[i]=tmp;break;
  }
  if(probe!=5)for(int i=0;i<size;i++)draw(region[i],null,false);
  // Only absent tiles use structural faces and crown proxies. Never layer both.
  if(probe!=5&&continuity!=null)for(int i=0;i<survey.count;i++){
   gapTile=survey.gaps[i];draw(continuity,null,false);
  }
  long terrainStart=app.profile?System.nanoTime():0;
  if(probe!=4)for(int i=0;i<size;i++)draw(region[i],null,false,true);
  if(probe!=4&&survey.count!=0)survey.draw(this,f);
  if(app.profile)landNs+=System.nanoTime()-terrainStart;
  if(probe!=5)for(int i=0;i<size;i++)draw(region[i],null,true);
  if(probe!=5&&continuity!=null)for(int i=0;i<survey.count;i++){
   gapTile=survey.gaps[i];draw(continuity,null,true);
  }
  // Opaque solids can reject expensive terrain fragments early. Fill only
  // uncovered depth with sky, then restore world transforms for actors.
  Mesh sky=meshes.get("dawn");
  if(sky!=null){
   System.arraycopy(f.view,0,skyMatrix,0,16);
   skyMatrix[12]=skyMatrix[13]=skyMatrix[14]=0;
   Matrix.multiplyMM(vp,0,projection,0,skyMatrix,0);
   glDepthRangef(1,1);glDepthFunc(GL_LEQUAL);draw(sky,null,false);
   glDepthRangef(0,1);glDepthFunc(GL_LESS);active=null;
   Matrix.multiplyMM(vp,0,projection,0,f.view,0);
  }
  cacheValid=record;
  }
  if(cacheValid){glBindVertexArray(0);restore();}
  long objects=app.profile?System.nanoTime():0;
  long issueStart=app.profile?android.os.Debug.threadCpuTimeNanos():0;
  Arrays.fill(groupedAt,0,f.count,false);
  if(early>=0){
   Rig.Draw person=f.list[early];
   heroPass=2;draw(meshes.get(person.name),person,false);heroPass=0;
   groupedAt[early]=true;shown++;
  }
  for(int i=0;i<f.count;i++){
   Rig.Draw d=f.list[i];Mesh m=meshes.get(d.name);
   if(groupedAt[i])continue;if(hidden(d)){rejected++;continue;}
   if(d.name.startsWith("Far"))farCount++;
   copies=1;
   // Only identical mesh and fade phase may share a vegetation draw.
   if((f.batch||probe==11)&&m!=null&&d.name.startsWith("prop")){
    for(int j=i+1;j<f.count&&copies<24;j++){
     Rig.Draw other=f.list[j];
     if(!groupedAt[j]&&other.coverage==d.coverage&&other.name.equals(d.name)&&!hidden(other)){
      if(copies==1)transform(d,0);
      transform(other,16*copies++);groupedAt[j]=true;
     }
    }
   }
   if((probe==1||probe==8)&&d.clip!=null||probe==2&&d.clip==null)continue;
   if(m!=null){shown+=copies;draw(m,d,false);}
   copies=1;
  }
  copies=1;glBindVertexArray(0);
  long issued=app.profile?System.nanoTime():0;
  if(app.profile){issueNs+=issued-objects;issueCpu+=android.os.Debug.threadCpuTimeNanos()-issueStart;}
  if(composite)optics.resolve();
  // The window depth is cleared next frame. Do not discard the backdrop
  // depth texture, optical depth input or the colour buffer to be presented.
  else if(!record&&!cacheValid)glInvalidateFramebuffer(GL_FRAMEBUFFER,1,transientDepth,0);
  if(app.profile)resolveNs+=System.nanoTime()-issued;
  if(app.profile){
   staticNs+=objects-scenery;actorsNs+=System.nanoTime()-objects;
   cpuNs+=android.os.Debug.threadCpuTimeNanos()-cpu;batches+=draws;faces+=triangles;
  }
  if(run!=null)run.endScene();
  if(run!=null)run.record(android.os.Debug.threadCpuTimeNanos()-cpu,System.nanoTime()-start,afterUpload-start,draws,triangles,shown,rejected,residentTextures,residentGeometry,maxChunk);
  submitNs+=System.nanoTime()-start;
  if(ok){
   ready=f.source;
   if(++warm==4){
    int err=glGetError();if(err!=GL_NO_ERROR)throw new IllegalStateException("GL "+err);
    Log.i("Dhara","FRAME_OK GLES3");
   }
  }
  if(stamp==0){
   paletteNs=animationNs=issueNs=issueCpu=resolveNs=paletteCount=0;
   stamp=start;submitNs=staticNs=landNs=actorsNs=cpuNs=streamNs=bytes=textureBytes=batches=faces=rigUs=hudUs=0;
  }
  else if(++frames>0&&start-stamp>=1000000000L){
   fps=Math.round(frames*1e9f/(start-stamp));
   if(app.profile)Log.i("Dhara","SAMPLE drawHz="+fps+" renderUsAvg="+submitNs/1000/Math.max(1,frames)+" batches="+draws+" tris="+triangles+" peakUploadUs="+peak/1000+" simulationUs="+simMicros+" textures="+images.size()+" reuse="+cacheValid);
   if(app.profile){
    long us=frames*1000L;
    int suppressed=0;
    for(int bits:nearTrees)suppressed+=Integer.bitCount(bits);
    Log.i("Dhara","CROWNS matched="+suppressed);
    Log.i("Dhara","SUBMIT tid="+android.os.Process.myTid()+" frames="+frames+" issueWall="+issueNs/us+" issueCpu="+issueCpu/us+" palette="+paletteNs/us+" paletteCount="+paletteCount+" pose="+(animationNs-paletteNs)/us+" resolve="+resolveNs/us);
    paletteNs=animationNs=issueNs=issueCpu=resolveNs=paletteCount=0;
    Log.i("Dhara","COST frames="+frames+" glCpuUs="+cpuNs/us+" sceneryUs="+staticNs/us+" terrainSubsetUs="+landNs/us+" objectsUs="+actorsNs/us+" uploadUs="+streamNs/us+" texBytes="+textureBytes+" totalBytes="+bytes+" draws="+batches/frames+" tris="+faces/frames+" rigUsTotal="+rigUs+" hudUsTotal="+hudUs+" savedCalls="+saved+" farDraws="+farCount+" warmCells="+extraCells+" warmBytes="+speculative+" partialRegionFrames="+missingFrames+" coverFrames="+survey.frames+" nearCover="+survey.close+" coverCells="+survey.submitted+" fadeDraws="+fading+" proxyCalls="+proxyCalls+" proxyFaces="+proxyFaces+" skipped="+proxySkipped);fading=proxyCalls=proxyFaces=proxySkipped=0;missingFrames=survey.frames=survey.close=survey.submitted=0;
    Log.i("Dhara","PARAMS frames="+frames+" saved="+uniformSaved+" sent="+uniformSent+" droppedLogs="+lostLogs.get()+" cached="+reuseState+" sky="+(horizon!=basic));
    uniformSaved=uniformSent=0;
    saved=farCount=0;
    staticNs=landNs=actorsNs=cpuNs=streamNs=bytes=textureBytes=batches=faces=rigUs=hudUs=0;
   }
   submitNs=0;frames=0;stamp=start;peak=0;simMicros=0;
  }
 }
}
