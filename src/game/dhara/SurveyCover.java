package game.dhara;
import static android.opengl.GLES30.*;
import java.nio.ByteBuffer;

/** Temporary surface for in-flight cell requests. No placement or physics changes. */
final class SurveyCover {
 static final String KEY="elevation";
 static Stage.Transfer encode(Basin basin){
  Stage.Transfer out=new Stage.Transfer();
  out.w=out.h=501;out.levels=1;out.payload=501*501*4;
  ByteBuffer data=out.bytes=ByteBuffer.allocateDirect(out.payload);
  byte[] src=basin.map;
  for(int i=4;i<4+501*501*7;i+=7){
   data.put(src[i]).put(src[i+1]).put(src[i+3]).put(src[i+5]);
  }
  data.flip();return out;
 }
 static final String VS="uniform highp sampler2D survey;uniform ivec2 origin;uniform mat4 viewProjection;out vec3 point;out vec2 material;"+
  "void main(){int t=gl_VertexID/6;int c=gl_VertexID%6;"+
  "ivec2 p=origin+ivec2(t%25,t/25)+ivec2(c==1||c==3||c==4?1:0,c==2||c>=4?1:0);"+
  "vec4 a=texelFetch(survey,p,0);vec2 pair=floor(a.rg*255.+.5);float h=dot(pair,vec2(1.,256.));"+
  "if(h>=32768.)h-=65536.;vec2 xz=vec2(p)*4.-1000.;point=vec3(xz.x,h*.01,-xz.y);"+
  "material=vec2(a.b,abs(a.a*255.-1.)<.5?1.:0.);gl_Position=viewProjection*vec4(point.x,max(0.,point.y),point.z,1.);}";
 static final String FS="precision highp float;uniform sampler2D field,road;in vec3 point;in vec2 material;out vec4 result;"+
  "void main(){vec3 g=texture(field,point.xz*.16).rgb*vec3(.82,.89,.58);"+
  "vec3 r=texture(road,point.xz*.20).rgb*vec3(1.13,.96,.74);"+
  "vec3 c=mix(g,r,material.y)*(.68+.64*material.x);if(point.y<0.)c=vec3(.18,.4,.41);"+
  "result=vec4(mix(c,vec3(.76,.82,.86),smoothstep(29.,92.,1./gl_FragCoord.w)),1.);}";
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
  glUniform1i(glGetUniformLocation(program,"field"),1);
  glUniform1i(glGetUniformLocation(program,"road"),3);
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
   glUniform2i(origin,col*25,row*25);glDrawArrays(GL_TRIANGLES,0,3750);
   s.draws++;s.triangles+=1250;submitted++;
  }
  if(any)frames++;
  if(near)close++;
 }
}
