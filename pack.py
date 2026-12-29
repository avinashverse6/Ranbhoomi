import ward,yards
"""Bake portable Dhara mesh data into shared-texture glTF 2.0 cells and skinned cast."""
import lane,vaults
from pathlib import Path
from math import *
import numpy as np
import sunlight,wardrobe,district
from PIL import Image,ImageEnhance,ImageOps
import subprocess,io,json,struct,zlib
D=Path("data");A=Path("assets");A.mkdir(exist_ok=True)
def packed(fmt,*args):return struct.pack('<'+fmt,*args)
textures={}
import hashlib
def shared(data):
 name='tex-'+hashlib.sha256(data).hexdigest()+('.png' if data.startswith(b'\x89PNG') else '.jpg')
 if not (A/name).exists(): (A/name).write_bytes(data)
 return name
def clay():
 # Recessed joints, fired-clay variation and overlapping rows, lit from upper left.
 y,x=np.mgrid[0:1024,0:1024]/1024
 raw=np.asarray(Image.open(D/'red_sandstone_wall.jpg').convert('L').resize((1024,1024)),float)
 row=(y*9).astype(int);u=x*14+row*.5;v=y*9-row
 variation=np.random.default_rng(35).uniform(.82,1.13,(9,14))[row,u.astype(int)%14]
 t=u%1
 shape=(.86+.19*np.sin(2*np.pi*(t+.1))+.17*v)
 edge=1-.5*np.exp(-v*29)-.34*np.exp(-np.minimum(t,1-t)*50)
 value=(1+(raw-raw.mean())*.005)*variation*shape*edge
 out=io.BytesIO()
 Image.fromarray(np.clip(value[:,:,None]*[190,117,77],0,255).astype('B')).save(out,'JPEG',quality=96)
 return out.getvalue()
textures['clay.jpg']=clay()
def texture(name,size):
 if name not in textures:
  image=Image.open(D/name);image.thumbnail((size,size))
  if name.endswith('png'):image=sunlight.foliage(image)
  if name=='plastered_wall_03_Diffuse.jpg':
   a=np.array(image.convert('L'),float)
   a=(a-a.mean())*1.86+166
   image=Image.fromarray(np.clip(a[:,:,None]*[1.09,1.025,.93],0,255).astype('B'))
  if 'fabric' in name:
   image=ImageOps.grayscale(image).point(lambda x:182+.27*x).convert('RGB')
   hide=Image.open(D/'leather_red_02_coll1.jpg').convert('L').resize((256,256))
   image.paste(hide.point(lambda x:142+.38*x).convert('RGB'),(256,256))
   image.paste((255,255,255),(0,0,32,32))
  elif name.endswith('jpg'):
   image=ImageEnhance.Color(image).enhance(.69).convert("RGB")
   image=ImageEnhance.Contrast(image).enhance(1.03)
  out=io.BytesIO();image.save(out,"PNG" if name.endswith("png") else "JPEG",quality=94)
  textures[name]=out.getvalue()
 return textures[name]
class Model:
 def __init__(self):
  self.b=bytearray()
  self.p=[]
  self.g=dict(asset=dict(version="2.0"),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(mesh=0)],meshes=[dict(primitives=self.p)],accessors=[],bufferViews=[],materials=[])
 def add(self,k,v):
  a=self.g.setdefault(k,[]);a.append(v);return len(a)-1
 def buffer(self,b):
  i=self.add('bufferViews',dict(buffer=0,byteOffset=len(self.b),byteLength=len(b)))
  self.b+=b;self.b+=bytes(-len(b)%4);return i
 def acc(self,v,fmt='f',kind=None):
  a=np.ascontiguousarray(v,dtype=fmt)
  k=kind or ['SCALAR','VEC2','VEC3','VEC4'][a.shape[1]-1]
  z=dict(type=k,count=len(a),componentType={'f':5126,'H':5123,'B':5121,'I':5125}[fmt],bufferView=self.buffer(a.tobytes()))
  if k=='VEC3':z.update(min=a.min(0).tolist(),max=a.max(0).tolist())
  return self.add('accessors',z)
 def mesh(self,v,c,idx=None,uv=None,tex=None,n=None,alpha=False):
  v=np.asarray(v,dtype='f')
  if not len(v):return
  f=np.arange(len(v)).reshape(-1,3) if idx is None else np.asarray(idx,dtype=int).reshape(-1,3)
  if n is None:
   t=v[f];normal=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);n=np.zeros_like(v)
   for col in f.T:np.add.at(n,col,normal)
  n=n/np.maximum(1.e-10,np.linalg.norm(n,axis=1)[:,None])
  n[np.linalg.norm(n,axis=1)<.9999]=[0,1,0]
  rgb=np.clip((np.broadcast_to(c,(len(v),3))/255.)**2.2*255,1,255)
  color=self.acc(np.column_stack((rgb,np.full(len(v),255))),'B')
  self.g['accessors'][color]['normalized']=True
  attrib=dict(POSITION=self.acc(v),NORMAL=self.acc(n),COLOR_0=color)
  pbr=dict(metallicFactor=0,roughnessFactor=.88)
  mat=dict(doubleSided=True,pbrMetallicRoughness=pbr)
  if tex=="wall.jpg":mat["name"]="FortFace"
  if tex=="Canopy.png":mat["name"]="CrownCard"
  if tex in ("sandstone_blocks_05.jpg","red_sandstone_wall.jpg","plastered_wall_03_Diffuse.jpg","clay_roof_tiles_02.jpg","wood_shutter.jpg"):mat["name"]="Architecture"
  if tex:
   if isinstance(tex,bytes):
    a=self.add('images',dict(bufferView=self.buffer(tex),mimeType='image/png'));tex='atlas.png'
   else:
    resolution=512 if 'fabric' in tex else 1024 if any(t in tex for t in ('sandstone','wall','wood_table','wood_shutter','clay_roof','Canopy')) else 512
    a=self.add('images',dict(uri=shared(texture(tex,resolution)),mimeType='image/png' if tex.endswith('png') else 'image/jpeg'))
   slot=dict(source=a)
   pbr['baseColorTexture']=dict(index=self.add('textures',slot))
   attrib['TEXCOORD_0']=self.acc(uv)
  if alpha:mat.update(alphaMode='MASK',alphaCutoff=.33)
  self.p.append(dict(attributes=attrib,indices=self.acc(f.reshape(-1,1),'H' if len(v)<65535 else 'I','SCALAR'),material=self.add('materials',mat)))
  return attrib
 def save(self,name):
  if name.isdigit():
   # Static terrain already carries slope colour and baked terrain shading.
   # Two equal-length headers can share all image and vertex payloads.
   for mat in self.g['materials']:
    tex=mat['pbrMetallicRoughness'].get('baseColorTexture')
    if not tex:continue
    t=self.g['textures'][tex['index']]
    if mat.get('alphaMode')=='MASK' or ('source' in t and self.g['images'][t['source']].get('mimeType')=='image/jpeg'):
     mat['extensions']={'KHR_materials_unlit':{}}
   if any('extensions' in mat for mat in self.g['materials']):
    self.g['extensionsUsed']=list(self.g.get('extensionsUsed',[]))+['KHR_materials_unlit']
  self.g['buffers']=[dict(byteLength=len(self.b))]
  j=json.dumps(self.g,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
  (A/(name+'.glb')).write_bytes(b'glTF'+packed('III',2,len(j)+len(self.b)+28,len(j))+b'JSON'+j+packed('I',len(self.b))+b'BIN\0'+self.b)
def close_hand(a,name):
 scale=np.array([.894/1.01,.102/.107,.915/1.018] if name in ('Runner','Ranger') else [1.13/1.01,.11/.107,1.114/1.018] if name in ('Court','Elder') else [1,1,1])
 palm=np.array([.49,1.08,.233]);along=np.array([.504,-.649,.564]);outer=np.array([.701,.689,.167]);axis=np.array([-.497,.310,.802])
 for p in a:
  if p[5]!=8 or p[6]>0:continue
  delta=p[:3]/scale-palm;t,y,z=delta@along,delta@outer,delta@axis
  if t<-.075 or abs(z)>.098 or abs(y)>.064:continue
  blend=min(1,(t+.075)/.038)
  if t>0:
   q=min(3.87,t*42);r=max(.0156,.025+y+t*.119)
   t,y,z=r*sin(q),r*cos(q)-.025,z*.91
  elif z>.035:
   f=min(1,(z-.035)/.025);q=f*1.55
   t,z,y=-.031+(t+.031)*cos(q)+(z-.035)*sin(q),.035+(z-.035)*cos(q)-(t+.031)*sin(q),y-f*.04
  p[:3]+=blend*(palm*scale+along*t+outer*y+axis*z-p[:3])
def actor(name):
 data=(D/(name+'.bytes')).read_bytes();n,t=struct.unpack_from('<ii',data)
 a=np.array(list(struct.iter_unpack('<fffIBBf',data[8:8+n*22])))
 close_hand(a,name)
 v=a[:,:3].copy();v[:,2]*=-1
 c=(a[:,3:4].astype(int)>>[16,8,0])&255
 uv=v[:,[0,1]]*[4.9,-4.9]
 exposed=(a[:,4]==9)|(abs(v[:,0])>.426)
 uv[exposed]=.022
 c=c.astype(float)
 c[exposed]*=[1.13,1.21,1.23]
 body=(abs(v[:,0])<.31)&(v[:,1]>.62)&(v[:,1]<1.47)
 folds=np.cos(v[:,1]*96+np.sin(v[:,0]*24)*2+v[:,2]*14)*np.exp(-((v[:,1]-1.14)/.22)**2)
 c[body]*=1+.088*folds[body,None]
 v[body,2]+=.0045*folds[body]*np.sign(v[body,2])
 faces=np.frombuffer(data,'<u2',t*3,8+n*22).reshape(-1,3)[:,::-1]
 a,v,c,uv,faces=wardrobe.dress(name,a,v,c,uv,faces)
 n=len(a)
 m=Model();at=m.mesh(v,np.clip(c*1.07,0,255),faces,uv,'fabric_pattern_07_col_1.jpg')
 at['JOINTS_0']=m.acc(np.column_stack((a[:,4:6],np.zeros((n,2)))),'B')
 at['WEIGHTS_0']=m.acc(np.column_stack((a[:,6],1-a[:,6],np.zeros((n,2)))))
 joints=np.array([[0,0,0],[-.118,.932,.014],[.118,.932,.014],[-.18,1.44,.011],[.18,1.44,.011],[-.169,.485,-.007],[.169,.485,-.007],[-.335,1.25,.013],[.335,1.25,.013],[0,1.54,0],[0,1.02,0]])
 parents=[0,0,0,10,10,1,2,3,4,10,0]
 inv=[]
 for i,j in enumerate(joints):
  node=dict(name='joint'+str(i),translation=(j-joints[parents[i]]).tolist())
  kids=[k+1 for k in range(1,11) if parents[k]==i]
  if kids:node['children']=kids
  m.add('nodes',node)
  matrix=np.eye(4);matrix[3,:3]=-j;inv.append(matrix.flatten())
 m.g['scenes'][0]['nodes'].append(1);m.g['nodes'][0]['skin']=0
 m.g['skins']=[dict(joints=list(range(1,12)),inverseBindMatrices=m.acc(inv,'f','MAT4'))]
 m.save(name)
for name in ('Guard','Court','Ranger','Scout','Runner','Elder'):actor(name)
p=bytearray(zlib.decompress((D/'Dhara.bytes').read_bytes(),-15))
grid=np.frombuffer(p,dtype=[('height','<i2'),('color','3u1'),('surface','u1'),('margin','u1')],count=501**2,offset=4).reshape(501,501)
cursor=4+501*501*7
def get(n):
 global cursor
 cursor+=n;return p[cursor-n:cursor]
def number():return struct.unpack('<I',get(4))[0]
objects=[[] for _ in range(400)]
for o in struct.iter_unpack('<B7f',get(number()*29)):
 k,x,z,y,w,d,a,h=o
 objects[int((x+1000)//100)+20*int((z+1000)//100)].append(o)
ward.terraces(grid,objects)
(A/'basin').write_bytes(p[:cursor])
furn=list(struct.iter_unpack('<B5f',get(21*number())))
# Keep the trader's clustered display together, clear of the south approach.
for j in range(1136,1140):
 k,x,y,z,a,s=furn[j]
 assert abs(x+330)<2 and abs(z+178)<1
 furn[j]=(k,x+1.25,y,z-.65,a,s)
market=io.BytesIO((D/'Market.bytes').read_bytes())
shapes=[]
for i in range(10):
 n=struct.unpack('<i',market.read(4))[0]
 shapes.append(np.frombuffer(market.read(n*20),'<f').reshape(-1,5))
props=['wooden_crate_01','wooden_stool_02','small_wooden_table_01','brass_pot_01','wicker_basket_01','large_castle_door','barrel_03','ceramic_pot','wooden_ladder_02','rock_07']
for i,shape in enumerate(shapes):
 m=Model();m.mesh(shape[:,:3]*[1,1,-1],[251,245,230],None,shape[:,3:],props[i]+'.jpg');m.save('prop'+str(i))
def grove_family(x,z):
 # Spatial groves break into mixed stands near their margins.
 return (10,17,18)[int(np.floor(2.6*sin(x*.016)+1.8*cos(z*.012)+.46*sin(x+z)))%3]
def foliage_models():
 with open(D/'Grove.bytes','rb') as f:
  def read():
   n=struct.unpack('<i',f.read(4))[0]
   return np.frombuffer(f.read(n*20),'<f').reshape(-1,5)
  trunk,crown,rock,fern=[read() for _ in range(4)]
 for number,name,diffuse,cutout,shape in [(10,'Broadleaf.png','island_tree_01_leaves_diff','island_tree_01_leaves_alpha',crown),(11,'Bracken.png','fern_02_Diffuse','fern_02_Alpha',fern)]:
  tex=Image.open(D/(diffuse+'.jpg')).convert('RGBA')
  tex.putalpha(Image.open(D/(cutout+'.jpg')).convert('L'))
  tex=sunlight.foliage(tex)
  buf=io.BytesIO();tex.save(buf,format='PNG');textures[name]=buf.getvalue()
  m=Model()
  if number==10:
   m.mesh(trunk[:,:3],[190,169,135],None,trunk[:,3:],'wood_table_001.jpg')
  pts=shape[:,:3].copy()
  if number==10:
   pts[:,1]=2.55+(pts[:,1]-2.55)*.82
   pts[:,[0,2]]*=.87
  shade=np.clip(.52+.42*pts[:,1]/max(.01,pts[:,1].max())-.075*pts[:,0],.4,1)
  # Soft crown normals follow the volume of the sampled island tree.
  normals=pts.copy();normals[:,1]-=pts[:,1].mean()
  normals/=np.maximum(.001,np.linalg.norm(normals,axis=1,keepdims=True))
  normals[:,1]+=1.16
  normals/=np.linalg.norm(normals,axis=1,keepdims=True)
  m.mesh(pts,shade[:,None]*[203,222,185],None,shape[:,3:],name,normals,True)
  m.save('prop'+str(number))
  if number==10:
   # Original regional silhouettes using the same licensed leaf UVs.
   for family in (17,18):
    tree=Model()
    def shape_stand(src):
     v=src.copy();x,y,z=v.T.copy()
     branch=np.clip((y-.35)/2.0,0,1)
     if family==17:
      v[:,0]=x*(1+.32*branch)
      v[:,2]=z*(1+.20*branch)
      v[:,1]=y*.86-.055*branch*(x*x+z*z)
     else:
      v[:,0]=x*(1-.22*branch)+.08*y
      v[:,2]=z*(1-.16*branch)
      v[:,1]=1.17*y+.13*branch*np.sin(x*1.7)
     return v
    tree.mesh(shape_stand(trunk[:,:3]),[155,147,126] if family==17 else [192,175,144],None,trunk[:,3:],'wood_table_001.jpg')
    tree.mesh(shape_stand(pts),shade[:,None]*([171,211,174] if family==17 else [224,234,175]),None,shape[:,3:],name,normals,True)
    if family==17:
     # Hanging aerial root bundles inside the trunk clearance.
     veins=[];uvs=[]
     for j in range(9):
      t=2*pi*j/9
      for side in range(5):
       for level,k in [(0,0),(1,0),(1,1),(0,0),(1,1),(0,1)]:
        ang=(side+k)*2*pi/5
        radius=.23+.32*level
        veins.append([radius*cos(t)+.027*cos(ang),.08+(1.75+.36*cos(j))*level,radius*sin(t)+.027*sin(ang)])
        uvs.append([(side+k)/5,level])
     tree.mesh(veins,[141,131,110],None,uvs,'wood_table_001.jpg')
    tree.save('prop'+str(family))
foliage_models()
for variant in range(3):
 clump=np.load(f'cast/meadow{variant}.npz')
 name=f'Colony{variant}.png'
 buf=io.BytesIO();Image.open(f'cast/meadow{variant}.webp').save(buf,'PNG');textures[name]=buf.getvalue()
 m=Model()
 v=clump['v'];height=np.clip(v[:,1:2]/v[:,1].max(),0,1)
 m.mesh(v,(.61+.39*height)*[235,247,208],clump['t'],clump['uv'],name,clump['n']+[0,.65,0],True)
 m.save('prop'+str(12+variant))
# Bounds come from the same transformed furniture vertices as the visible instance.
with (A/'basin').open('ab') as blockers:
 for k,x,y,z,a,s in furn:
  shape=shapes[k][:,:3]*s
  half=np.ptp(shape,axis=0)*.5
  if half[1]<.10:continue
  blockers.write(packed('B6f',30+k,x,z,y,float(half[0]),float(half[2]),-radians(a)))
with (A/'placements').open('wb') as out:
 for k,x,y,z,a,s in furn:out.write(packed('B5f',k,x,y,z,radians(a),s))
 for tile in objects:
  for k,x,z,y,w,d,a,h in tile:
   if k in (0,2):
    floor=grid['height'][round((z+1000)/4),round((x+1000)/4)]*.01
    out.write(packed('B5f',grove_family(x,z) if k==0 else 11,x,floor-.07,z,a,h/4.28 if k==0 else 2.84))
ground=grid['height']*.01
gy,gx=np.gradient(ground,4)
slope=np.hypot(gy,gx)
sunlight.sky()
# Prepass in survey coordinates so shadows cross cell boundaries.
blocks,homes=ward.build(objects,ground,A/'placements')
faceData=[];cast=[[] for _ in range(400)]
for ci in range(400):
 count=number()
 faces=np.frombuffer(zlib.decompress(get(number()),-15),dtype=[('xyz','<i2',(3,3)),('color','4u1')])
 assert len(faces)==count
 faces=district.raise_roofs(ward.strip(faces,ci,homes),ci,[o for o in objects[ci] if not ward.chosen(o)])
 faceData.append(faces)
 xyz=faces['xyz']*.01+[ci%20*100+50,ci//20*100+50,0]
 if blocks[ci]:xyz=np.concatenate([xyz]+[np.array(v).reshape(-1,3,3)[:,:,[0,2,1]]*[1,-1,1]+[1000,1000,0] for v,_,_ in blocks[ci].values()])
 floor=ground[np.rint(xyz[:,:,1]/4).astype(int).clip(0,500),np.rint(xyz[:,:,0]/4).astype(int).clip(0,500)]
 above=np.maximum(0,xyz[:,:,2]-floor)
 projected=xyz[:,:,:2]+above[:,:,None]*[.94,-.56]
 for pts in projected[above.max(1)>.16]:
  lo,hi=(np.stack([pts.min(0),pts.max(0)])//100).astype(int).clip(0,19)
  for j in range(lo[1],hi[1]+1):
   for k in range(lo[0],hi[0]+1):cast[j*20+k].append(tuple(((pts-[100*k,100*j])*4).astype(int).ravel().tolist()))
additions=lane.build(Model,A,textures,objects,cast,ground)
vaults.build(additions)
# Exact foliage texels stay in the same world positions. Trim only transparent
# margins, allowing extra room for filtering on smaller mip levels.
def foliage_outline(tex):
 alpha=np.array(Image.open(D/tex).convert('RGBA'))[:,:,3]
 h,w=alpha.shape
 y,x=np.where(alpha>12)
 v=(y+.5)/h;u=(x+.5)/w
 cuts=np.linspace(max(0,v.min()-.035),min(1,v.max()+.035),5 if tex=='Canopy.png' else 3)
 left=[];right=[]
 for i,t in enumerate(cuts):
  region=u[(v>=cuts[max(i-1,0)])&(v<=cuts[min(i+1,len(cuts)-1)])]
  left.append(max(0,region.min()-.032));right.append(min(1,region.max()+.032))
 assert np.all((u>=np.interp(v,cuts,left))&(u<=np.interp(v,cuts,right)))
 pts=[]
 for i in range(len(cuts)-1):
  for side,j in [(left,i+1),(right,i+1),(left,i),(right,i+1),(right,i),(left,i)]:
   pts.append((2*side[j]-1,1-cuts[j]))
 print('Foliage area',tex,round(float(np.sum(np.diff(cuts)*((np.subtract(right,left)[1:]+np.subtract(right,left)[:-1])*.5))),3))
 return pts
outline={t:foliage_outline(t) for t in ('Canopy.png','Thicket.png','Tuft.png')}
def cell(i):
 m=Model();ix=i%20;iz=i//20
 Z,X=np.mgrid[iz*25:iz*25+26,ix*25:ix*25+26].reshape(2,-1)
 v=np.stack((X*4-1000,ground[Z,X],1000-Z*4),1)
 n=np.stack((-gx[Z,X],np.ones(len(X)),gy[Z,X]),1)
 idx=np.arange(676).reshape(26,26)[:-1,:-1].ravel()[:,None]+[0,1,26,1,27,26]
 if v[:,1].max()>=0:
  tint=np.minimum(255,grid['color'][Z,X].astype(float)*.49+[145,153,152])
  tint=np.minimum(255,tint*yards.meadow(v[:,0],-v[:,2],v[:,1]))
  atlas=sunlight.paint(grid,ground,slope,i,objects,cast[i],homes,furn)
  m.mesh(v,tint,idx,np.stack((X-ix*25,Z-iz*25),1)/25,atlas,n)
 if v[:,1].min()<0:
  water=v[[0,25,650,675]].copy();water[:,1]=0
  water[abs(water)==1000]*=1.4
  m.mesh(water,[51,125,133],[0,1,2,1,3,2])
 district.houses(m,[o for o in objects[i] if not ward.chosen(o)])
 for mat,(points,colors,coords) in blocks[i].items():m.mesh(points,colors,None,coords,mat)
 district.upstairs(m,objects[i])
 for pts,rgb,uv,tex in additions[i]:m.mesh(pts,rgb,None,uv,tex)
 faces=faceData[i]
 for mask,tex in [(faces['color'][:,3]<94,'sandstone_blocks_05.jpg'),(faces['color'][:,3]==96,'red_sandstone_wall.jpg'),(faces['color'][:,3]==115,'plastered_wall_03_Diffuse.jpg'),(faces['color'][:,3]>=120,'wood_table_001.jpg')]:
  if not mask.any():continue
  pts=faces['xyz'][mask][:,:,[0,2,1]]*[.01,.01,-.01]+[ix*100-950,0,950-iz*100]
  a,b,c=pts.transpose(1,0,2);d=abs(np.cross(b-a,c-a)).argmax(1)
  uv=np.stack((np.where((d==0)[:,None],pts[:,:,2],pts[:,:,0]),np.where((d==1)[:,None],pts[:,:,2],-pts[:,:,1])),2)
  color=faces['color'][mask,:3].astype(float)
  level=pts[:,:,1].mean(1)-ground[np.rint((1000-pts[:,:,2].mean(1))/4).astype(int),np.rint((1000+pts[:,:,0].mean(1))/4).astype(int)]
  color*=1-.34*np.exp(-np.maximum(0,level[:,None]))
  if tex.startswith('red'):
   tex='clay.jpg'
   color=color*.31+[181,176,169]
   # Tile courses follow the high-to-low fall of each roof.
   major=(np.abs(np.cross(b-a,c-a)[:,0])>np.abs(np.cross(b-a,c-a)[:,2]))[:,None]
   uv=np.stack((np.where(major,pts[:,:,2],pts[:,:,0]),-pts[:,:,1]*2.35),2)
  if tex.startswith('plaster') and i in (145,146,165,166,167):
   # Lime and earth colour variations on the same surveyed walls.
   tone=([235,212,174],[222,171,131],[201,215,187])[i%3]
   color=color*.21+np.asarray(tone)*.88
  elif tex.startswith('plaster'):
   color=np.clip(color*.44+([149,146,136],[152,131,119],[134,147,144],[164,148,115])[i%4],0,255)

  if tex.startswith('wood'):color=color*.62+[118,107,91]
  # Exterior walls face ambient bounce even on the side away from the sun.
  if not tex.startswith('wood'):color=color*.92+[27,25,21]
  rgb=color.repeat(3,0)
  if tex.startswith('plaster'):
   # Bounce falls away under the eaves and at the damp stone sill.
   local=pts[:,:,1].reshape(-1)-ground[np.rint((1000-pts[:,:,2].reshape(-1))/4).astype(int),np.rint((1000+pts[:,:,0].reshape(-1))/4).astype(int)]
   rgb*=np.clip(.99-.29*np.exp(-np.abs(local-3.75)*4)-.23*np.exp(-np.abs(local-.32)*4),.55,1)[:,None]
  if tex.startswith(('clay','plaster','sandstone')):
   # Sun-bleached ridges, cooler recesses and broad wash bands.
   X,Y,Z=pts.reshape(-1,3).T
   drift=np.sin(X*.47+Z*.23)+.52*np.cos(Z*1.28-X*.36+.35*Y)
   if tex.startswith('clay'):
    rgb=rgb*(.95+.073*drift[:,None])*[1.045,.97,.90]
   else:
    rgb=rgb*(.96+.054*drift[:,None])+[0,2,5]
   rgb=np.minimum(255,rgb)
  m.mesh(pts.reshape(-1,3),rgb,None,uv.reshape(-1,2)*(.34 if tex.startswith('clay') else .53),tex)
 for kinds,tex in [([0],'Canopy.png'),([2],'Thicket.png'),([3,4],'Tuft.png')]:
  pts=[];uv=[];rgb=[]
  for k,x,z,y,w,d,a,h in objects[i]:
   if k not in kinds:continue
   y=ground[round((z+1000)/4),round((x+1000)/4)]-.14
   if k==0:
    species=grove_family(x,z)
    w*=(.79+.18*sin(a*9+x))*{10:1,17:1.26,18:.81}[species]
    h*=(.90+.13*cos(z))*{10:1,17:.84,18:1.17}[species]
   for ang in ([a,a+pi/3,a+2*pi/3] if k==0 else [a,a+pi/2]):
    for side,top in outline[tex]:
     pts.append([x+side*w*cos(ang),y+(h+.24)*top,-z+side*w*sin(ang)])
     uv.append([(side+1)/2,1-top]);rgb.append([255,201,109] if k==4 else [216+28*sin(x),235+18*cos(z),201+40*cos(x)])
  if pts:
   foliage=np.array(rgb)*(.64+.3*(1-np.array(uv)[:,1:]))
   # Continuous crown-light gradient across the shared silhouette.
   xyz=np.asarray(pts);U,V=np.asarray(uv).T
   tint=np.sin(.31*xyz[:,0]-.18*xyz[:,2])
   foliage*=np.stack((.99+.08*tint,1.01+.035*tint,1.10-.08*tint),1)
   normals=np.stack((.54*(U-.5),.84-.31*V,.18*np.cos(xyz[:,0]*.8)),1)
   normals/=np.linalg.norm(normals,axis=1)[:,None]
   m.mesh(pts,np.minimum(255,foliage),None,uv,tex,normals,True)
 rocks=[(x,y,z,a,h) for k,x,z,y,w,d,a,h in objects[i] if k==5]
 for x,y,z,a,h in rocks:
  with (A/'placements').open('ab') as out:out.write(packed('B5f',9,x,y,z,a,h))
 # Seed meadow colonies on the rendered triangle planes, clear of hard structures.
 rng=np.random.default_rng(443+i)
 centers=rng.uniform(2,98,(144 if any(o[0]==6 for o in objects[i]) else 96,2))
 cards=[];colors=[];uv=[];plants=bytearray()
 structures=[o for o in objects[i] if o[0] in (6,7,8,12)]
 for u,vv in centers:
  x=ix*100+u-1000;z=iz*100+vv-1000
  if any(abs(x-o[1])<max(o[4],o[5])+1.3 and abs(z-o[2])<max(o[4],o[5])+1.3 for o in structures):continue
  for _ in range(3):
   X=x+rng.uniform(-1.7,1.7);Z=z+rng.uniform(-1.7,1.7)
   tx=(X+1000)/4;tz=(Z+1000)/4
   if grid['surface'][round(tz),round(tx)]!=0 or grid['margin'][round(tz),round(tx)]<108:continue
   r,c=int(tz),int(tx);a,b=tx-c,tz-r;sign=1
   if a+b>1:r+=1;c+=1;sign=-1;a=1-a;b=1-b
   h=(1-a-b)*ground[r,c]+a*ground[r,c+sign]+b*ground[r+sign,c]
   if h<.2:continue
   ang=rng.uniform(0,pi);w=rng.uniform(.55,1.25)
   meadow=.5+.25*sin(.083*X+.027*Z)+.25*cos(.069*Z-.014*X)
   if meadow<.16:continue
   w*=.56+.86*meadow
   if _!=2:
    plants.extend(packed('B5f',12+int(abs(X+Z))%3,X,h-.012,Z,ang,2.75*w))
    continue
   for side,top in [(-1,0),(1,0),(-1,1),(1,0),(1,1),(-1,1)]:
    cards.append([X+side*w*cos(ang),h+w*(.96*top-.19),-Z+side*w*sin(ang)])
    colors.append([184+top*70,178+top*74,136+top*62]);uv.append([(side+1)/2,1-top])
 with (A/'placements').open('ab') as out:out.write(plants)
 if cards:m.mesh(cards,colors,None,uv,'Tuft.png',np.tile([0,1,0],(len(cards),1)),True)
 m.save(str(i))
for i in range(400):cell(i)
assert cursor==len(p)
print('Districts',len(objects),'furniture',len(furn),'GLB bytes',sum(f.stat().st_size for f in A.glob('*.glb')))
# Original diegetic pickups and wind cart. Loft cross sections around a local spine.
def equipment(id):
 points=[];colors=[];indices=[]
 def loft(sections,color,sides=12,axis=1,origin=(0,0,0)):
  start=len(points)
  for i,(height,width,depth,offset) in enumerate(sections):
   for j in range(sides):
    angle=(j+.5)*tau/sides
    p=[offset+width*cos(angle),height,depth*sin(angle)]
    p[axis],p[1]=p[1],p[axis]
    points.append(np.add(origin,p));colors.append(color)
    if i:
     k=start+i*sides+j;l=start+i*sides+(j+1)%sides
     indices.extend([k-sides,k,l,l,l-sides,k-sides])
  end=len(points)-sides
  for i in range(1,sides-1):indices.extend([start,start+i,start+i+1,end,end+i+1,end+i])
 def rod(a,b,r,c,axis=1,origin=(0,0,0)):
  loft([(a,r,r,0),(b,r,r,0)],c,10,axis,origin)
 brass=[209,152,83];iron=[127,148,154];dark=[61,47,38];oak=[138,82,49]
 if id<3:
  rod(-.13,.10,.019,dark)
  for j in range(6):rod(-.1+j*.032,-.094+j*.032,.02,brass)
  rod(-.095,.095,.016,brass,0,(0,.103,0))
  if id==0:
   loft([(.11,.025,.009,0),(.41,.024,.007,.018),(.62,.018,.006,.065),(.7,.001,.001,.093)],iron,8)
   for j in range(8):
    rod(-.096+j*.024,-.089+j*.024,.0205,[98,66,39])
   for side in [-1,1]:
    loft([(.112,.012,.002,0),(.41,.011,.002,.018),(.62,.002,.001,.065)],[76,89,97],6,1,(0,0,.007*side))
  if id==1:
   rod(.1,.91,.018,oak);loft([(.91,.023,.023,0),(.99,.056,.021,0),(1.19,.001,.001,0)],iron,6)
  if id==2:
   rod(.1,.61,.024,oak);loft([(.55,.034,.034,0),(.62,.115,.115,0),(.72,.14,.14,0),(.80,.11,.11,0),(.85,.039,.039,0)],brass,16)
   rod(.68,.74,.143,iron,1);rod(.54,.58,.055,brass,1)
 elif id==3:
  loft([(x,.018,.015,.28*x*x) for x in np.linspace(-.68,.68,24)],oak)
  rod(-.68,.68,.0025,iron,1,(.129,0,0))
 elif id==4:
  loft([(-.12,.072,.072,0),(-.08,.111,.111,0),(.035,.108,.108,0),(.082,.045,.045,0),(.105,.046,.046,0)],[153,48,37])
  rod(-.021,.022,.112,brass);rod(.106,.136,.042,oak)
 elif id==5:
  loft([(-.19,.16,.116,0),(-.12,.178,.128,0),(.145,.232,.16,0),(.195,.121,.094,0)],iron)
  rod(-.21,.21,.019,brass,0,(0,.125,.13))
 elif id==6:
  loft([(-.15,.143,.128,0),(.08,.135,.125,0),(.13,.077,.073,0)],oak)
  rod(-.029,.025,.145,brass)
 else:
  def beam(a,b,r,c):
   a,b=np.array(a),np.array(b);axis=b-a;axis/=np.linalg.norm(axis)
   u=np.cross([0,0,1] if abs(axis[2])<.92 else [0,1,0],axis)
   u/=np.linalg.norm(u);v=np.cross(axis,u)
   start=len(points)
   for end in (a,b):
    for j in range(6):
     points.append(end+r*(cos(j*pi/3)*u+sin(j*pi/3)*v));colors.append(c)
   for j in range(6):
    k=start+j;l=start+(j+1)%6;indices.extend([k,l,l+6,k,l+6,k+6])
  for s in [-1,1]:
   for z in (-.81,.81):
    ox=s*.79
    def rim(q):return (ox,.38+.34*cos(q),z+.34*sin(q))
    for j in range(28):
     q=tau*j/28
     beam(rim(q),rim(q+tau/28),.043,dark)
     if j%2==0:beam((ox,.38,z),rim(q),.019,oak)
    for r,c in [(.074,brass)]:
     loft([(-.043,r,r,0),(.043,r,r,0)],c,24,0,(ox,.38,z))
    rod(-.8,.8,.044,iron,0,(0,.38,z))
   rod(-1.12,1.12,.088,oak,2,(s*.53,.55,0))
   for height in [.79,.9,1.01]:rod(-1,1,.052,oak,2,(s*.57,height,0))
   for z in [-.84,-.33,.47,.88]:
    rod(.56,1.1,.037,dark,1,(s*.61,0,z))
    rod(.95,1.02,.04,brass,1,(s*.61,0,z))
   beam((s*.46,.56,-1),(s*.34,.72,-1.72),.042,oak)
   for z in [-.93,.93]:rod(.54,.96,.045,oak,1,(s*.53,0,z))
  for z in np.linspace(-.96,.96,12):rod(-.61,.61,.091,oak,0,(0,.62,z))
  # Low curved canvas over the rear cargo rack, open at the driver's seat.
  for j in range(15):
   s=j/14;z=.21+.84*s
   for k in range(19):
    angle=k*pi/18
    x=.635*cos(angle);y=1.06+(.52+.018*cos(6*pi*s))*sin(angle)
    idx=len(points);points.append((x,y,z))
    colors.append([201,172,122] if j not in (0,2,12,14) else [79,111,101])
    if j*k:indices.extend([idx-20,idx-1,idx,idx-20,idx,idx-19])

 m=Model()
 if id==7:
  coord=np.array(points)
  m.mesh(points,np.minimum(255,np.array(colors)*1.27),indices,coord[:,[0,1]]*.5+coord[:,2:3]*.65,'wood_table_001.jpg')
 elif id==5:
  # Curved fabric-and-hide front, contrasting piping and crossed straps.
  for j in range(3):
   loft([(-.174+j*.062,.181+j*.01,.133+j*.007,0),(-.159+j*.062,.184+j*.01,.135+j*.007,0)],brass,16)
  for side in [-1,1]:
   for face in [-1,1]:
    loft([(-.14,.023,.009,side*.042),(.102,.025,.012,side*.117),(.167,.031,.008,side*.123)],[151,106,65],8,1,(0,0,face*.142))
  uv=np.array(points)[:,[0,1]]*2
  textures['hide.png']=district.finish('Field.Hide')
  m.mesh(points,np.minimum(255,np.array(colors)*1.32+[32,29,28]),indices,uv,'hide.png')
 else:m.mesh(points,colors,indices)
 m.save('gear'+str(id))
for i in range(8):equipment(i)
# Original closed travel case. Same local origin as the carried loot mesh.
def sleeve():
 m=Model()
 verts=[];rgb=[];idx=[]
 for y,w,c in [(-.13,.021,[69,45,32]),(.07,.022,[92,65,46]),(.08,.058,[183,142,77]),(.12,.058,[173,128,63]),(.13,.043,[82,51,30]),(.64,.032,[103,66,43]),(.65,.034,[193,147,84]),(.71,.015,[140,96,47]),(.72,0,[142,93,44])]:
  k=len(verts)
  for j in range(10):
   t=j*pi/5
   verts.append([w*cos(t)+max(0,y-.32)**2*.47,y,.68*w*sin(t)]);rgb.append(c)
   if k:
    a=k+j;b=k+(j+1)%10;idx.extend([a-10,a,b,b,b-10,a-10])
 # One worn leather draw, with brass piping and two stitched wraps.
 uv=np.asarray(verts)[:,[0,1]]*[3.6,1.75]+.24
 shade=np.array(rgb,float)
 for i,(x,y,z) in enumerate(verts):
  shade[i]*=.88+.19*cos(2*pi*(i%10)/10)
 for cy in (.12,.31):
  for off in (-.012,.012):
   start=len(verts)
   for i in range(11):
    t=i*2*pi/10
    for dy in (-.006,.006):
     h=cy+off+dy
     verts.append([.048*cos(t),h,.034*sin(t)])
     uv=np.vstack((uv,[i/12,h]))
     shade=np.vstack((shade,[179,144,97] if dy<0 else [122,90,58]))
     if i and dy>0:
      a=start+2*i;idx.extend([a-2,a-1,a,a,a-1,a+1])
 textures['case.png']=district.finish('Field.Ash')
 m.mesh(verts,np.minimum(255,shade*1.8),idx,uv,'case.png');m.save('Sleeve')
sleeve()
import arrival
arrival.build(Model)
# A tapered amber streak marks the visual event until impact.
streak=Model()
streak.mesh([[0,y,0] if r==0 else [r*cos(t),y,r*sin(t)] for y,r in [(-.42,0),(.26,.028),(.46,0)] for t in np.arange(6)*pi/3],[255,188,71],[[i,(i+1)%6+6,i+6] for i in range(6)]+[[i+6,(i+1)%6+6,i+12] for i in range(6)])
streak.save('Ash')
# Soft ambient occlusion beneath dynamic subjects, separate from sunlight.
m=Model();p=[];tri=[];rgba=[]
for j,(rad,opacity) in enumerate([(.001,145),(.46,96),(.74,42),(1,0)]):
 for k in range(24):
  t=tau*k/24
  p.append((rad*.49*sin(t),0,rad*.31*cos(t)))
  rgba.append([8,5,4,opacity])
  if j:
   i=j*24+k;l=j*24+(k+1)%24
   tri.extend([i-24,i,l,l,l-24,i-24])
a=m.mesh(p,[12,9,8],tri)
a['COLOR_0']=m.acc(rgba,'B');m.g['accessors'][a['COLOR_0']]['normalized']=True
m.g['materials'][0].update(alphaMode='BLEND',extensions={'KHR_materials_unlit':{}})
m.g['extensionsUsed']=['KHR_materials_unlit']
m.save('gear8')

def travel_lod():
 raw=(A/'courier.glb').read_bytes()
 n=struct.unpack_from('<I',raw,12)[0]
 g=json.loads(raw[20:20+n]);base=raw[28+n:]
 blob=zlib.decompress((D/'trail.dat').read_bytes())
 n=struct.unpack_from('<I',blob)[0]
 l=json.loads(blob[4:4+n]);data=bytearray(blob[4+n:])
 names=[g['nodes'][j]['name'] for j in g['skins'][0]['joints']]
 order=np.array([names.index(s) for s in l['joints']])
 assert sorted(order)==list(range(75))
 def array(d,b,i):
  a=d['accessors'][i];v=d['bufferViews'][a['bufferView']]
  return np.frombuffer(b,dtype={5126:'<f',5121:'B',5123:'<H'}[a['componentType']],offset=v.get('byteOffset',0)+a.get('byteOffset',0),count=a['count']*{'VEC4':4,'MAT4':16}[a['type']]).reshape(a['count'],-1)
 diff=np.max(abs(array(l,data,l['bind'])-array(g,base,g['skins'][0]['inverseBindMatrices'])[order]),axis=1)
 assert all(d<.0001 or name=='Flight' for d,name in zip(diff,l['joints']))
 materials=[m['name'] for m in g['materials']]
 seen=set()
 for mesh in l['meshes']:
  for p in mesh['primitives']:
   j=p['attributes']['JOINTS_0']
   if j not in seen:
    joints=array(l,data,j);assert not np.any((joints==l['joints'].index('Flight')) & (array(l,data,p['attributes']['WEIGHTS_0'])>0));joints[:]=order[joints];seen.add(j)
   p['material']=materials.index(l['materials'][p['material']])
   p['indices']+=len(g['accessors'])
   for k in p['attributes']:p['attributes'][k]+=len(g['accessors'])
  g['meshes'][[m['name'] for m in g['meshes']].index(mesh['name'])]=mesh
 for a in l['accessors']:a['bufferView']+=len(g['bufferViews'])
 for v in l['bufferViews']:v['byteOffset']=v.get('byteOffset',0)+len(base)
 g['accessors']+=l['accessors'];g['bufferViews']+=l['bufferViews']
 base+=data
 for m in g['materials']:
  # Retain source weave maps for the offline fabric shading pass.
  p=m.get('pbrMetallicRoughness',{});p.pop('metallicRoughnessTexture',None)
  p['roughnessFactor']=.79
 # Compact accessors and views. Keep animation samplers and skin bindings intact.
 refs=[(p,'indices') for m in g['meshes'] for p in m['primitives']]
 refs+=[(p['attributes'],k) for m in g['meshes'] for p in m['primitives'] for k in p['attributes']]
 refs+=[(s,k) for a in g['animations'] for s in a['samplers'] for k in ('input','output')]
 refs+=[(s,'inverseBindMatrices') for s in g['skins']]
 ids=sorted({d[k] for d,k in refs});remap={i:j for j,i in enumerate(ids)}
 for d,k in refs:d[k]=remap[d[k]]
 g['accessors']=[g['accessors'][i] for i in ids]
 b=bytearray();views=[];mapping={}
 for a in g['accessors']+g['images']:
  i=a['bufferView']
  if i not in mapping:
   v=g['bufferViews'][i];start=v.get('byteOffset',0)
   b.extend(bytes(-len(b)%4));v['byteOffset']=len(b);b.extend(base[start:start+v['byteLength']])
   mapping[i]=len(views);views.append(v)
  a['bufferView']=mapping[i]
 g['bufferViews']=views
 b.extend(bytes(-len(b)%4));g['buffers']=[dict(byteLength=len(b))]
 j=json.dumps(g,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
 (A/'travel.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(j)+len(b),len(j),b'JSON')+j+struct.pack('<I4s',len(b),b'BIN\0')+b)
travel_lod()

def suncrest():
 from math import sin,cos,tau
 textures['crest.png']=district.finish('Field.Bronze')
 v=[];c=[];uv=[]
 gold=(255,242,210);blue=(60,106,166);dark=(110,90,86)
 def quad(a,b,d,e,color):
  for p in [a,b,d,a,d,e]:
   v.append(p);c.append(color);uv.append((p[0]+p[2]*.63,p[1]+p[2]*.43))
 def save(name,tex='crest.png'):
  m=Model();m.mesh(v,c,None,uv,tex);m.save(name)
  print(name,len(v)//3)
  v.clear();c.clear();uv.clear()
 def disc(y,z,r):
  for i in range(32):
   a=i*tau/32;b=(i+1)*tau/32
   def pt(t,s,h):return (r*sin(t)*s,y+r*cos(t)*s,z-r*h)
   for s,t,h,j,col in [(1,.92,0,.05,gold),(.92,.75,.05,.02,blue),(.75,.32,.02,.13,gold if i%2 else dark),(.32,.26,.13,.18,gold),(.26,.01,.18,.24,blue)]:
    quad(pt(a,s,h),pt(b,s,h),pt(b,t,j),pt(a,t,j),col)
 for side in (-1,1):
  for i in range(10):
   def rib(k,h):
    t=k/10
    return (side*(.77+.06*sin(t*3.14)+.04*h),.62+h*(.66+.29*cos(t*4)+.19*t),-3.41+1.32*t)
   for l,u,col in [(0,.07,gold),(.07,.45,dark),(.45,.5,gold),(.5,.92,blue if i%2 else (70,117,168)),(.92,1,gold)]:
    quad(rib(i,l),rib(i+1,l),rib(i+1,u),rib(i,u),col)
  for i in range(7):
   def wing(t,h):
    return (side*(.74+t*.16),1.22+t*.88+h*(.46-.30*t),-3.13-.36*t+.23*h)
   for l,u,col in [(0,.1,gold),(.1,.85,blue),(.85,1,gold)]:
    quad(wing(i/7,l),wing((i+1)/7,l),wing((i+1)/7,u),wing(i/7,u),col)
 for l,h,col in [(.56,.64,gold),(.64,1.33,blue),(1.33,1.39,gold)]:
  quad((-.8,l,-3.41),(.8,l,-3.41),(.8,h,-3.41),(-.8,h,-3.41),col)
 disc(1,-3.42,.41);save('Suncrest')
 disc(.33,0,.32);save('Ward')
 for i in range(48):
  def node(k,r):return (sin(k*tau/48)*r,.16,cos(k*tau/48)*r)
  for l,h in [(.92,1),(.79,.81)]:
   quad(node(i,l),node(i+1,l),node(i+1,h),node(i,h),(255,177,48))
 save('Aura',None)
 # A short amber stroke travels with the virtual arrow.
 for i in range(6):
  def tip(k,y,r):return (r*sin(tau*k/6),y,r*cos(tau*k/6))
  quad(tip(i,-.03,.032),tip(i+1,-.03,.032),tip(i+1,-.74,.003),tip(i,-.74,.003),(255,196,76))
 save('Glint',None)
suncrest()

def skiff():
 # Double-ended valley ferry with a flared prow, inset gunwales and slatted deck.
 m=Model();points=[];uv=[];tint=[]
 def strip(a,b,c,d,col):
  span=np.linalg.norm(np.subtract(a,d))
  for i,v in enumerate((a,b,c,a,c,d)):
   points.append(v);tint.append(col)
   uv.append((span*(i in (2,4,5)),.19*(i in (1,2,4))))
 def section(t,u,h):
  line=max(0,1-abs(t)**2.75)
  return (.73*u*(.07+.93*line**.73),h+.23*t*t+.17*max(0,-t)**5,2.04*t)
 dark=(97,70,46);wood=(241,208,158);gold=(255,199,108);blue=(85,149,152)
 profile=[(0,-.31),(.61,-.15),(.91,.10),(1,.29),(1,.37),(.93,.37),(.88,.10),(.5,.055),(0,.055)]
 for side in (-1,1):
  for j in range(24):
   a=j/12-1;b=(j+1)/12-1
   for k,col in enumerate((dark,wood,blue,gold,wood,dark,wood,wood)):
    u,h=profile[k];v,l=profile[k+1]
    strip(section(a,u*side,h),section(a,v*side,l),section(b,v*side,l),section(b,u*side,h),col)
   for k in (0,1,2):
    h=.085+k*.065
    strip(section(a,.96*side,h),section(a,.99*side,h+.01),section(b,.99*side,h+.01),section(b,.96*side,h),dark)
 for j in range(-9,10):
  z=j*.094
  strip(section(z,-.83,.108),section(z,.83,.108),section(z+.09,.83,.108),section(z+.09,-.83,.108),wood if j%2 else (208,172,128))
 for z in (-.62,0,.6):
  for k in range(3):
   a=z-.06+.04*k;b=a+.038
   strip(section(a,-.96,.39),section(a,.96,.39),section(b,.96,.39),section(b,-.96,.39),gold if k==1 else wood)
   for s in (-.73,.73):
    strip(section(a,s,.11),section(a,s,.39),section(b,s,.39),section(b,s,.11),dark)
 m.mesh(points,tint,None,uv,'wood_table_001.jpg');m.save('Skiff')
skiff()
