"""Linux Mesa GLES3 fragment harness. Requires PyOpenGL, NumPy, Pillow and EGL.
Runs the fragment bodies without Unity's shader translator or vertex stage."""
import os,re,ctypes
from pathlib import Path
os.environ.update(PYOPENGL_PLATFORM="egl",EGL_PLATFORM="surfaceless",LIBGL_ALWAYS_SOFTWARE="1")
from OpenGL.EGL import *
from OpenGL.GL import *
from PIL import Image
d=eglGetDisplay(EGL_DEFAULT_DISPLAY)
assert eglInitialize(d,None,None)
attr=(EGLint*13)(EGL_SURFACE_TYPE,EGL_PBUFFER_BIT,EGL_RENDERABLE_TYPE,64,EGL_RED_SIZE,8,EGL_BLUE_SIZE,8,EGL_GREEN_SIZE,8,EGL_DEPTH_SIZE,24,EGL_NONE)
cfg=(EGLConfig*1)()
num=EGLint()
assert eglChooseConfig(d,attr,cfg,1,num) and num.value
ctx=eglCreateContext(d,cfg[0],EGL_NO_CONTEXT,(EGLint*3)(EGL_CONTEXT_CLIENT_VERSION,3,EGL_NONE))
surf=eglCreatePbufferSurface(d,cfg[0],(EGLint*5)(EGL_WIDTH,960,EGL_HEIGHT,540,EGL_NONE))
assert eglMakeCurrent(d,surf,surf,ctx)
glViewport(0,0,64,64)
print(glGetString(GL_VERSION),glGetString(GL_RENDERER))
def stage(kind,code):
 s=glCreateShader(kind);glShaderSource(s,code);glCompileShader(s)
 assert glGetShaderiv(s,GL_COMPILE_STATUS),glGetShaderInfoLog(s)
 return s
vert=stage(GL_VERTEX_SHADER,"""#version 300 es
void main(){gl_Position=vec4(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.,0.,1.);}""")
root=Path('Assets/Resources')
bind=dict(re.findall(r'SetTexture\("(_\w+)",Resources.Load<Texture2D>\("(\w+)"',Path('Assets/Scripts/Courtyard.cs').read_text()))
bind['_Sky']='kloofendal_48d_partly_cloudy_puresky'
tiles=[]
for name,tags in [('Monsoon',[0,244]),('Sandstone',[85,115,140,170,203,255]),('Orchard',[16,28,44,55])]:
 src=(root/(name+'.shader')).read_text()
 slots=re.search(r'sampler2D (.*?);',src)[1].split(',')
 assert len(slots)<=8
 body=src.split('float4 frag(F i):SV_Target {')[1].split('ENDCG')[0]
 frag=stage(GL_FRAGMENT_SHADER,"""#version 300 es
precision highp float;
#define float2 vec2
#define float3 vec3
#define float4 vec4
#define lerp mix
#define tex2D texture
#define frac fract
#define saturate(x) clamp(x,0.,1.)
#define clip(x) if((x)<0.) discard
uniform float kind;
const vec4 _Time=vec4(0.);
const vec4 _Ring=vec4(0.,0.,5000.,0.);
struct F {vec3 world;vec2 st;vec4 shade;vec4 data;};
out vec4 pixel;
uniform sampler2D """+','.join(slots)+""";
vec4 run(F i){"""+body+"""
void main(){
 vec2 uv=gl_FragCoord.xy/64.;
 pixel=run(F(vec3(uv.x*9.,0.,uv.y*9.),uv,vec4(.83,.81,.71,kind),vec4(.63,0.,5.,1.)));
}""")
 prog=glCreateProgram();glAttachShader(prog,vert);glAttachShader(prog,frag);glLinkProgram(prog)
 assert glGetProgramiv(prog,GL_LINK_STATUS),glGetProgramInfoLog(prog)
 glUseProgram(prog)
 for black in (False,True):
  for j,key in enumerate(slots):
   glActiveTexture(GL_TEXTURE0+j);glBindTexture(GL_TEXTURE_2D,glGenTextures(1))
   glUniform1i(glGetUniformLocation(prog,key),j)
   im=Image.new('RGBA',(64,64),(0,0,0,255))
   if not black or key in ('_Mask','_Cut'):
    if key=='_Sky':im=Image.new('RGBA',(64,64),(145,176,206,255))
    else:
     path=next(p for p in root.glob(bind[key]+'.*') if p.suffix in ('.png','.jpg'))
     im=Image.open(path).convert('RGBA').resize((64,64))
   glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA,64,64,0,GL_RGBA,GL_UNSIGNED_BYTE,im.tobytes())
   glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_LINEAR)
  counts=[]
  for tag in tags:
   glUniform1f(glGetUniformLocation(prog,'kind'),tag/255)
   glClearColor(0,0,0,0);glClear(GL_COLOR_BUFFER_BIT);glDrawArrays(GL_TRIANGLES,0,3)
   data=glReadPixels(0,0,64,64,GL_RGBA,GL_UNSIGNED_BYTE)
   im=Image.frombytes('RGBA',(64,64),data).convert('RGB')
   count=sum(max(p)>20 for p in (im.get_flattened_data() if hasattr(im,'get_flattened_data') else im.getdata()))
   assert count>(10 if name=='Orchard' else 4000),(name,tag,count)
   counts.append(count)
   tiles.append((black,im.copy()))
  print(name,'zero RGB' if black else 'texture',counts)

sheet=Image.new('RGB',(64*12,128))
for row in (False,True):
 for k,img in enumerate(im for black,im in tiles if black==row):
  sheet.paste(img,(k*64,int(row)*64))
sheet.resize((1536,256),Image.Resampling.NEAREST).save('/tmp/Surface-GLES.jpg',quality=96)

# Perspective integration using the geometry emitted by the C# host.
import numpy as np,tempfile
glViewport(0,0,960,540)
glEnable(GL_DEPTH_TEST)
glClearColor(.64,.75,.84,1)
glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT)
cloud=Path(tempfile.gettempdir())/'valley-mesh.bin'
v=np.fromfile(cloud,dtype=[('p','<3f'),('c','4u1'),('uv','<2f')])
p=v['p'].reshape(-1,3,3)
n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
n/=np.maximum(.000001,np.linalg.norm(n,axis=1)[:,None])
tags=v['c'][:,3]
land=np.isin(tags,[0,244])
plant=np.isin(tags,[16,28,30,44,55])
packed=np.column_stack([v['p'],v['c']/255.,v['uv'],n.repeat(3,axis=0)]).astype('f')
for name,mask in [('Monsoon',land),('Sandstone',~(land|plant)),('Orchard',plant)]:
 src=(root/(name+'.shader')).read_text()
 slots=re.search(r'sampler2D (.*?);',src)[1].split(',')
 body=src.split('float4 frag(F i):SV_Target {')[1].split('ENDCG')[0]
 common="""#version 300 es
precision highp float;
#define float2 vec2
#define float3 vec3
#define float4 vec4
#define lerp mix
#define tex2D texture
#define frac fract
#define saturate(x) clamp(x,0.,1.)
#define clip(x) if((x)<0.) discard
const vec4 _Time=vec4(0.);
const vec4 _Ring=vec4(0.,0.,5000.,0.);
struct F {vec3 world;vec2 st;vec4 shade;vec4 data;};
"""
 vs=stage(GL_VERTEX_SHADER,common+"""
 layout(location=0) in vec3 pos;
 layout(location=1) in vec4 tint;
 layout(location=2) in vec2 st;
 layout(location=3) in vec3 norm;
 out F info;
 void main(){
 vec3 eye=vec3(-310.,16.85,-193.);
 vec3 f=normalize(vec3(-21.,1.25,-12.));
 vec3 right=normalize(cross(vec3(0.,1.,0.),f));
 vec3 off=pos-eye;
 float z=dot(off,f);
 gl_Position=vec4(dot(off,right)*1.32,dot(off,cross(f,right))*2.347,z*1.00105-.2001,z);
 info=F(pos,st,tint,vec4(max(0.,dot(norm,vec3(-.53,.76,-.38))),1.-abs(norm.y),length(off),1.));
 if(tint.a>.31 && tint.a<.75 && abs(tint.a-.549)>.004)
 info.st=abs(norm.y)>.58?pos.xz:vec2(abs(norm.x)>.7?pos.z:pos.x,pos.y);
 }""")
 fs=stage(GL_FRAGMENT_SHADER,common+'in F info;out vec4 pixel;uniform sampler2D '+','.join(slots)+';vec4 run(F i){'+body+'void main(){pixel=run(info);}')
 prog=glCreateProgram();glAttachShader(prog,vs);glAttachShader(prog,fs);glLinkProgram(prog)
 assert glGetProgramiv(prog,GL_LINK_STATUS),glGetProgramInfoLog(prog)
 glUseProgram(prog)
 for j,key in enumerate(slots):
  glActiveTexture(GL_TEXTURE0+j);glBindTexture(GL_TEXTURE_2D,glGenTextures(1))
  glUniform1i(glGetUniformLocation(prog,key),j)
  im=Image.new('RGBA',(512,512),(145,176,206,255))
  if key!='_Sky':
   path=next(p for p in root.glob(bind[key]+'.*') if p.suffix in ('.png','.jpg'))
   im=Image.open(path).convert('RGBA').resize((512,512)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
  glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA,512,512,0,GL_RGBA,GL_UNSIGNED_BYTE,im.tobytes())
  glGenerateMipmap(GL_TEXTURE_2D)
  glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_LINEAR_MIPMAP_LINEAR)
 vertices=packed[mask]
 glBindBuffer(GL_ARRAY_BUFFER,glGenBuffers(1))
 glBufferData(GL_ARRAY_BUFFER,vertices.nbytes,vertices,GL_STATIC_DRAW)
 for j,(width,start) in enumerate([(3,0),(4,12),(2,28),(3,36)]):
  glEnableVertexAttribArray(j)
  glVertexAttribPointer(j,width,GL_FLOAT,GL_FALSE,48,ctypes.c_void_p(start))
 glDrawArrays(GL_TRIANGLES,0,len(vertices))
data=glReadPixels(0,0,960,540,GL_RGBA,GL_UNSIGNED_BYTE)
im=Image.frombytes('RGBA',(960,540),data).convert('RGB').transpose(Image.Transpose.FLIP_TOP_BOTTOM)
im.save('/tmp/Dhara-GLES.jpg',quality=95)
rgb=np.asarray(im)
assert rgb.std()>20 and (rgb.max(axis=2)<20).mean()<.01
print('Dhara RGB std',rgb.std(),'dark fraction',(rgb.max(axis=2)<20).mean())
