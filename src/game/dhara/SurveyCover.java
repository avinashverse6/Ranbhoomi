package game.dhara;
import static android.opengl.GLES30.*;
import java.nio.ByteBuffer;

/** Temporary surface for in-flight cell requests. No placement or physics changes. */
final class SurveyCover {
 static final String KEY="elevation";
 static Stage.Transfer encode(byte[] src){
  Stage.Transfer out=new Stage.Transfer();
  out.w=1002;out.h=501;out.levels=1;out.payload=out.w*out.h*4;
  if(src.length!=out.payload)throw new IllegalArgumentException("cover-field");
  out.bytes=ByteBuffer.allocateDirect(out.payload);out.bytes.put(src).flip();return out;
 }
 static final String VS="uniform highp sampler2D survey;uniform ivec2 origin;uniform mat4 viewProjection;out vec3 world;out vec2 st;out vec4 color;out float fog;out float slope;"+
  "void main(){int t=gl_VertexID/6;int c=gl_VertexID%6;"+
  "ivec2 p=origin+ivec2(t%25,t/25)+ivec2(c==1||c==3||c==4?1:0,c==2||c>=4?1:0);"+
  "vec4 a=texelFetch(survey,p,0);vec2 pair=floor(a.rg*255.+.5);float h=dot(pair,vec2(1.,256.));"+
  "if(h>=32768.)h-=65536.;vec2 xz=vec2(p)*4.-1000.;world=vec3(xz.x,h*.01,-xz.y);"+
  "vec4 b=texelFetch(survey,p+ivec2(501,0),0);st=a.ba;color=vec4(b.rgb*2.,1.);slope=b.a;"+
  "gl_Position=viewProjection*vec4(world.x,max(0.,world.y),world.z,1.);fog=smoothstep(29.,92.,gl_Position.w);}";
 static final String FS=Stage.FS+Stage.LAND.replace("texture(tex,st).rgb","vec3(st,1./1.13)")
  .replace("result=vec4(mix(c*color.rgb*m.b*1.13","result=vec4(mix(world.y<0.?vec3(.18,.4,.41):c*color.rgb");
 // Depth visibility before translucent geometry and HUD. No synchronous readback.
 final boolean trace;
 final int[] ids=new int[32],result=new int[1];
 final String[] pending=new String[32];
 int slot;
 void poll(){
  if(!trace)return;
  for(int i=0;i<ids.length;i++)if(pending[i]!=null){
   glGetQueryObjectuiv(ids[i],GL_QUERY_RESULT_AVAILABLE,result,0);
   if(result[0]==0)continue;
   glGetQueryObjectuiv(ids[i],GL_QUERY_RESULT,result,0);
   android.util.Log.i("Dhara","COVER_DEPTH "+pending[i]+" "+result[0]);pending[i]=null;
  }
 }
 final int program,origin,matrix;
 final int[] gaps=new int[9]; int count,frames,close,submitted;
 SurveyCover(Stage s){
  int v=s.shader(GL_VERTEX_SHADER,VS),f=s.shader(GL_FRAGMENT_SHADER,FS);
  program=glCreateProgram();glAttachShader(program,v);glAttachShader(program,f);
  glLinkProgram(program);glDeleteShader(v);glDeleteShader(f);
  int[] status=new int[1];glGetProgramiv(program,GL_LINK_STATUS,status,0);
  if(status[0]==0)throw new IllegalStateException(glGetProgramInfoLog(program));
  origin=glGetUniformLocation(program,"origin");matrix=glGetUniformLocation(program,"viewProjection");
  glUseProgram(program);
  String[] channels={"survey","grass","soil","track","stone","shore"};
  for(int i=0;i<channels.length;i++)glUniform1i(glGetUniformLocation(program,channels[i]),i);
  glUniform1i(glGetUniformLocation(program,"coast"),15);
  trace=s.app.profile&&s.app.getIntent().getBooleanExtra("traceCover",false);
  if(trace)glGenQueries(ids.length,ids,0);
 }
 final float[] bounds=new float[6];
 void draw(Stage s,Rig f){
  boolean any=false,near=false;
  for(int i=0;i<count;i++){
   int col=gaps[i]%20,row=gaps[i]/20;
   float x=col*100-1000,z=row*100-1000;
   bounds[0]=x;bounds[1]=-1;bounds[2]=-z-100;
   bounds[3]=x+100;bounds[4]=328;bounds[5]=-z;
   if(s.outside(bounds))continue;
   if(!any){
    glBindVertexArray(0);glUseProgram(program);s.active=null;
    glUniformMatrix4fv(matrix,1,false,s.vp,0);
    glBindTexture(GL_TEXTURE_2D,s.images.get(KEY).id);any=true;
   }
   float dx=Math.max(0,Math.abs(f.hx-x-50)-50),dz=Math.max(0,Math.abs(f.hz-z-50)-50);
   near|=dx*dx+dz*dz<400;
   boolean sample=trace&&pending[slot]==null;
   if(sample){
    float ahead=(x+50-f.hx)*f.dx+(z+50-f.hz)*f.dz;
    pending[slot]=gaps[i]+" "+System.nanoTime()+" "+Math.sqrt(dx*dx+dz*dz)+" "+ahead+" "+f.hx+" "+f.hz;
    glBeginQuery(GL_ANY_SAMPLES_PASSED,ids[slot]);
   }else if(trace)android.util.Log.i("Dhara","COVER_OVERFLOW");
   glUniform2i(origin,col*25,row*25);glDrawArrays(GL_TRIANGLES,0,3750);
   if(sample){glEndQuery(GL_ANY_SAMPLES_PASSED);slot=(slot+1)%ids.length;}
   s.draws++;s.triangles+=1250;submitted++;
  }
  if(any)frames++;
  if(near)close++;
 }
}
