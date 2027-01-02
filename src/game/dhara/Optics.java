package game.dhara;
import static android.opengl.GLES30.*;

/** High-only, independently selectable. World resolution never changes. */
final class Optics {
 static final int MIRROR=1,GLOW=2,AIR=4,GRADE=8;
 final Stage s;
 final int[] fb=new int[5],tex=new int[7],check=new int[1];
 int w,h,qw,qh,extract,blur,scatter,finish,enabled;
 boolean hdr,failed;int rejected;
 Optics(Stage s){this.s=s;}
 static final String VS="out vec2 uv;void main(){uv=vec2(gl_VertexID==1?2.:0.,gl_VertexID==2?2.:0.);gl_Position=vec4(2.*uv-1.,0.,1.);}";
 static final String FS="precision highp float;in vec2 uv;out vec4 dst;uniform highp sampler2D src,zbuf,glow,haze;uniform vec2 stepUV;uniform int flags;"+
 "float distanceAt(vec2 p){return 8.64/(96.-texture(zbuf,p).r*95.91);}";
 static final String EXTRACT="void main(){vec3 b=vec3(0.);for(int i=0;i<4;i++){vec2 o=vec2(i%2,i/2)-.5;"+
 "vec3 c=texture(src,uv+o*stepUV).rgb;float a=max(c.r,max(c.g,c.b));b+=c*smoothstep(.91,1.12,a)*.25;}dst=vec4(b,1.);}";
 static final String BLUR="void main(){vec3 b=.227027*texture(src,uv).rgb;"+
 "b+=.316216*(texture(src,uv-1.384615*stepUV).rgb+texture(src,uv+1.384615*stepUV).rgb);"+
 "b+=.070270*(texture(src,uv-3.230769*stepUV).rgb+texture(src,uv+3.230769*stepUV).rgb);dst=vec4(b,1.);}";
 // Integrate a height-varying, sunlit medium to the visible surface at quarter scale.
 static final String SCATTER="uniform mat3 basis;uniform vec3 origin;void main(){float z=distanceAt(uv);vec3 ray=basis*vec3(uv*2.-1.,1.);"+
 "float ds=min(z,75.)/8.;float trans=1.;vec3 sum=vec3(0.);vec3 sun=normalize(vec3(-.64,.67,.38));"+
 // Estimate direct light visibility from four screen-space depth tests.
 // Offscreen occluders are unknown. Retain diffuse sky fill in shade.
 "float mu=dot(normalize(ray),sun);float phase=.31+.23*inversesqrt(pow(max(.25,1.2025-.9*mu),3.));"+
 "vec3 light=vec3(dot(basis[0],sun)/dot(basis[0],basis[0]),dot(basis[1],sun)/dot(basis[1],basis[1]),dot(basis[2],sun));"+
 "float vis=1.;"+
 "for(int i=0;i<8;i++){vec3 p=origin+ray*(float(i)+.5)*ds;float density=.0036*exp(-.037*max(0.,p.y));"+
 "if(i%2==0){float t=(float(i)+1.)*ds;float reach=min(6.,.32*t);float q=max(.01,t+reach*light.z);"+
 "vec2 tap=.5+.5*((2.*uv-1.)*t+light.xy*reach)/q;vec2 edge=min(tap,1.-tap);"+
 "float inside=smoothstep(0.,.07,min(edge.x,edge.y));float blocker=distanceAt(clamp(tap,0.,1.));"+
 "vis=1.-.68*inside*smoothstep(.25,1.65,q-blocker);}float a=1.-exp(-density*ds*length(ray));"+
 "sum+=trans*a*vis*phase*vec3(1.,.87,.64);trans*=1.-a;}dst=vec4(sum,z/96.);}";
 static final String FINISH="void main(){vec3 a=texture(src,uv).rgb;vec3 c=decodeSRGB(a);"+
 "if((flags&2)!=0)c+=.27*texture(glow,uv).rgb;"+
 "if((flags&4)!=0){float d=distanceAt(uv);vec2 t=uv/stepUV-.5;vec2 f=fract(t);vec3 sum=vec3(0.);float total=.001;"+
 "for(int i=0;i<4;i++){vec2 off=vec2(i%2,i/2);vec4 b=texture(haze,(floor(t)+off+.5)*stepUV);"+
 "vec2 k=mix(1.-f,f,off);float weight=k.x*k.y/(1.+abs(d-96.*b.a)*2.);sum+=b.rgb*weight;total+=weight;}"+
 "c=mix(c,vec3(1.),clamp(sum/total,0.,.15));}"+
 "if((flags&8)!=0){float l=dot(c,vec3(.2126,.7152,.0722));c*=mix(vec3(.95,.99,1.06),vec3(1.06,1.01,.94),smoothstep(.02,.72,l));"+
 "c=c*(1.15+.13*c)/(1.+.32*c);}dst=vec4(encodeSRGB(c),1.);}";
 int program(String body){
  int id=glCreateProgram(),v=0,f=0;
  try{v=s.shader(GL_VERTEX_SHADER,VS);f=s.shader(GL_FRAGMENT_SHADER,FS+(body==FINISH?Stage.TRANSFER:"")+body);
  glAttachShader(id,v);glAttachShader(id,f);glLinkProgram(id);
  glGetProgramiv(id,GL_LINK_STATUS,check,0);
  if(check[0]==0)throw new IllegalStateException(glGetProgramInfoLog(id));
  }catch(IllegalStateException bad){glDeleteProgram(id);throw bad;}
  finally{if(v!=0)glDeleteShader(v);if(f!=0)glDeleteShader(f);}
  glUseProgram(id);
  glUniform1i(glGetUniformLocation(id,"zbuf"),1);
  glUniform1i(glGetUniformLocation(id,"glow"),2);
  glUniform1i(glGetUniformLocation(id,"haze"),3);
  return id;
 }
 void dispose(){
  if(w!=0){Stage.deleteTextures(tex.length,tex,0);glDeleteFramebuffers(fb.length,fb,0);w=0;}
  enabled=0;
 }
 void attach(int n,int x,int y,boolean depth,boolean half){
  Stage.bind2D(tex[n]);
  glTexStorage2D(GL_TEXTURE_2D,1,depth?GL_DEPTH_COMPONENT24:half?GL_RGBA16F:GL_RGBA8,x,y);
  glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,depth?GL_NEAREST:GL_LINEAR);
  glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MAG_FILTER,depth?GL_NEAREST:GL_LINEAR);
  glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_WRAP_S,GL_CLAMP_TO_EDGE);
  glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_WRAP_T,GL_CLAMP_TO_EDGE);
  glFramebufferTexture2D(GL_FRAMEBUFFER,depth?GL_DEPTH_ATTACHMENT:GL_COLOR_ATTACHMENT0,GL_TEXTURE_2D,tex[n],0);
 }
 long payload;
 boolean init(int mask){
  payload=0;
  w=s.width;h=s.height;qw=Math.max(1,w/4);qh=Math.max(1,h/4);
  Stage.genTextures(tex.length,tex,0);glGenFramebuffers(fb.length,fb,0);
  for(int i=0;i<5;i++){
   if(i==0&&mask==MIRROR||i==4&&(mask&MIRROR)==0||i==3&&(mask&AIR)==0||
      (i==1||i==2)&&(mask&GLOW)==0)continue;
   payload+=i==0?(long)w*h*(hdr?12:8):(long)qw*qh*(i==4||i<=2&&hdr?8:4);
   glBindFramebuffer(GL_FRAMEBUFFER,fb[i]);
   attach(i,i==0?w:qw,i==0?h:qh,false,hdr&&i<=2);
   if(i==0||i==4)attach(i==0?5:6,i==0?w:qw,i==0?h:qh,true,false);
   boolean complete=glCheckFramebufferStatus(GL_FRAMEBUFFER)==GL_FRAMEBUFFER_COMPLETE;
   int error=glGetError();
   if(error!=GL_NO_ERROR||!complete)return false;
   if(s.app.profile&&s.app.getIntent().getBooleanExtra("testfailTarget",false))return false;
  }
  return true;
 }
 boolean prepare(int mask){
  mask&=~rejected;
  if(mask==0||failed){dispose();return false;}
  if(mask!=enabled||w!=s.width||h!=s.height){
   dispose();
   try{
    if((mask&GLOW)!=0&&blur==0){
     try{extract=program(EXTRACT);blur=program(BLUR);}
     catch(IllegalStateException bad){rejected|=GLOW;android.util.Log.w("Dhara","GLOW fallback");}
    }
    if((mask&AIR)!=0&&scatter==0){
     try{
      if(s.app.profile&&s.app.getIntent().getBooleanExtra("testfailMist",false))throw new IllegalStateException("test");
      scatter=program(SCATTER);
     }catch(IllegalStateException bad){rejected|=AIR;android.util.Log.w("Dhara","AIR fallback");}
    }
    mask&=~rejected;
    if(mask==0)return false;
    if(mask!=MIRROR&&finish==0)finish=program(FINISH);
    hdr=(mask&GLOW)!=0&&!(s.app.profile&&s.app.getIntent().getBooleanExtra("ldr",false))&&glGetString(GL_EXTENSIONS).contains("GL_EXT_color_buffer_float");
    if(!init(mask)){
     dispose();if(!hdr)throw new IllegalStateException("incomplete LDR targets");hdr=false;
     if(!init(mask))throw new IllegalStateException("incomplete post targets");
    }
    android.util.Log.i("Dhara","OPTICS ready hdr="+hdr+" size="+w+"x"+h+" bytes="+payload+" mask="+mask);
   }catch(IllegalStateException bad){
    failed=true;dispose();android.util.Log.w("Dhara","OPTICS fallback "+bad.getMessage());
   }finally{glBindFramebuffer(GL_FRAMEBUFFER,0);s.active=null;}
  }
  enabled=failed?0:mask;return enabled!=0;
 }
 void target(int index){
  glBindFramebuffer(GL_FRAMEBUFFER,fb[index]);glViewport(0,0,index==0?w:qw,index==0?h:qh);
  glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT);
 }
 void texture(int unit,int idx){glActiveTexture(GL_TEXTURE0+unit);Stage.bind2D(tex[idx]);}
 void pass(int id,int dest,int input,float u,float v){
  glBindFramebuffer(GL_FRAMEBUFFER,dest<0?0:fb[dest]);
  glViewport(0,0,dest<0?w:qw,dest<0?h:qh);
  glUseProgram(id);texture(0,input);glUniform2f(glGetUniformLocation(id,"stepUV"),u,v);
  glDrawArrays(GL_TRIANGLES,0,3);s.draws++;s.triangles++;
 }
 final float[] basis=new float[9];
 void resolve(){
  glDisable(GL_DEPTH_TEST);glBindVertexArray(0);
  if((enabled&GLOW)!=0){
   pass(extract,1,0,2f/w,2f/h);pass(blur,2,1,1f/qw,0);pass(blur,1,2,0,1f/qh);
  }
  texture(1,5);
  if((enabled&AIR)!=0){
   float[] inv=s.inverseCamera;
   for(int i=0;i<3;i++){basis[i]=inv[i]/s.projection[0];basis[i+3]=inv[4+i]/s.projection[5];basis[i+6]=-inv[8+i];}
   glUseProgram(scatter);
   glUniformMatrix3fv(glGetUniformLocation(scatter,"basis"),1,false,basis,0);
   glUniform3fv(glGetUniformLocation(scatter,"origin"),1,inv,12);
   pass(scatter,3,0,0,0);
  }
  texture(2,1);texture(3,3);glUseProgram(finish);
  glUniform1i(glGetUniformLocation(finish,"flags"),enabled);
  pass(finish,-1,0,1f/qw,1f/qh);
  glEnable(GL_DEPTH_TEST);s.active=null;
 }
}
