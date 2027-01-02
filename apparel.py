"""Original Dhara cloth and leather geometry in the courier's bind coordinates."""
import numpy as np
from PIL import Image,ImageFilter
import io

def bag():
 # Ring lofts share the outfit spine. Curvature, piping, load wrinkles and
 # seams are actual surface relief and remain visible from oblique views.
 vs=[];tri=[]
 def layer(x,z,rings,color,n=16,p=.52,crease=0,band=False):
  start=len(vs)
  for j,(y,w,d) in enumerate(rings):
   for i in range(n+1):
    a=i*np.pi*2/n
    def shape(t):return np.sign(t)*abs(t)**p
    u,v=shape(np.sin(a)),shape(np.cos(a))
    wave=crease*np.sin(16*u+31*y)*np.cos(y*47)
    shift=.006*np.sin((y-1)*8)
    pos=[x+w*u+shift,y+wave*.4,z+v*(d+wave)+.034*max(0,y-1.29)]
    tone=(.72 if j==0 else 1.09 if j==len(rings)-1 else 1)*np.array(color)/255
    bend=-.53 if j==0 else .6 if j==len(rings)-1 else 0
    normal=[u**3,bend,v**3]
    tex=[.02+.45*i/n+(.5 if band else 0),.04+.90*(y-rings[0][0])/max(.001,rings[-1][0]-rings[0][0])]
    vs.append([*pos,*tex,*tone,1,*normal,16,15,0,0,.81,.19,0,0])
    if j and i:
     k=len(vs)-1;tri.extend((k-n-2,k-n-1,k,k-n-2,k,k-1))
  for j in (0,len(rings)-1):
   base=start+j*(n+1)
   for i in range(1,n-1):tri.extend([base,base+i,base+i+1])
 wax=[142,119,81];leather=[77,52,35];edge=[48,42,34];nickel=[191,165,118]
 layer(0,-.189,[(.989,.084,.037),(1.014,.134,.062),(1.073,.147,.081),(1.19,.141,.073),(1.27,.153,.078),(1.345,.137,.067),(1.382,.116,.055),(1.401,.081,.028)],wax,24,crease=.004)
 layer(0,-.22,[(1.226,.111,.045),(1.238,.144,.059),(1.26,.148,.059),(1.32,.146,.055),(1.365,.118,.04),(1.393,.088,.02)], [164,139,93],20,crease=.002)
 layer(0,-.225,[(1.225,.113,.046),(1.234,.145,.059),(1.243,.146,.058)],leather,20,band=True)
 layer(0,-.259,[(1.033,.089,.018),(1.048,.116,.039),(1.14,.122,.046),(1.179,.109,.036),(1.19,.094,.018)],[107,99,70],20,crease=.002)
 layer(0,-.263,[(1.137,.118,.045),(1.149,.123,.046),(1.16,.122,.044)],edge,20,band=True)
 for side in (-1,1):
  x=side*.083
  layer(x,-.278,[(1.051,.009,.018),(1.089,.012,.029),(1.175,.012,.022),(1.222,.012,.006),(1.266,.012,.007),(1.335,.012,.004),(1.366,.013,.002)],leather,8,band=True)
  for y in (1.198,1.217):
   layer(x,-.293,[(y,.017,.004),(y+.005,.017,.004)],nickel,8,band=True)
  for dx in (-.015,.015):layer(x+dx,-.293,[(1.2,.003,.004),(1.222,.003,.004)],nickel,6,band=True)
  layer(side*.142,-.189,[(1.028,.015,.035),(1.052,.032,.064),(1.142,.037,.06),(1.162,.034,.057)],wax,12)
  layer(side*.143,-.189,[(1.135,.039,.064),(1.15,.038,.064)],edge,12,band=True)
  layer(side*.106,-.124,[(1.26,.019,.032),(1.36,.024,.036),(1.414,.018,.048),(1.442,.013,.043)],leather,8,band=True)
  # Leather loops over the side pockets at the animated stow anchors.
  for y in (1.081,1.263):
   x=side*(.163+(y-1.08)*.11)
   layer(x,-.229,[(y-.018,.057,.046),(y-.012,.061,.054),(y+.012,.061,.054),(y+.018,.057,.046)],leather,12,band=True)
   layer(x,-.281,[(y-.012,.011,.005),(y+.012,.011,.005)],nickel,8,band=True)
 # A folded storm cape, stitched edge and twin retaining bands. Same
 # spine palette and cloth atlas as the pack, no additional render pass.
 def cape(xs,radius,color,strap=False):
  for j,x in enumerate(xs):
   for i in range(13):
    a=i*np.pi/6
    c,s=np.cos(a),np.sin(a)
    r=radius[j]*(1+.047*np.sin(3*a+17*x))
    y=1.375+.016*(x/.16)**2
    shade=.72+.23*max(0,c)+.07*np.cos(56*x+2*a)
    n=np.array([-.21 if j==0 else .21 if j==len(xs)-1 else 0,c,-s])
    n/=np.linalg.norm(n)
    vs.append([x,y+r*c,-.241-r*s,.025+.44*j/(len(xs)-1)+.5*strap,.05+.9*i/12,
               *(np.array(color)*shade/255),1,*n,16,15,0,0,.81,.19,0,0])
    if i and j:
     k=len(vs)-1;tri.extend((k-14,k-1,k,k-14,k,k-13))
 cape([-.164,-.163,-.151,-.117,-.08,-.025,.036,.085,.116,.15,.163,.164],
      [.001,.039,.045,.043,.039,.045,.046,.039,.043,.045,.039,.001],[84,103,108])
 for side in (-1,1):
  x=side*.087
  cape([x-.014,x-.011,x+.011,x+.014],[.041,.047,.047,.041],[133,84,47],True)
  x=side*.154
  cape([x-.004,x+.004],[.046,.046],[183,154,100])
  # Raised pocket seams plus a folded leather base at each corner.
  layer(side*.112,-.286,[(1.051,.005,.006),(1.09,.005,.009),(1.132,.005,.006)],leather,6,band=True)
  layer(side*.135,-.194,[(1.01,.019,.022),(1.024,.032,.043),(1.048,.036,.054)],leather,10,band=True)
 # Mixed cloth / weathered leather single atlas. Both scans already credited.
 tex=Image.new('RGB',(1024,512))
 for x,name in enumerate(('fabric_pattern_07_col_1','leather_red_02_coll1')):
  src=np.asarray(Image.open('data/'+name+'.jpg').convert('L').resize((512,512)),float)
  # Avoid baking a broad repeating stripe into every narrow seam UV.
  fine=src-np.asarray(Image.fromarray(src.astype('f')).convert('L').filter(ImageFilter.GaussianBlur(5)))
  gray=np.uint8(np.clip(210+fine*(1.15 if x else .76)+(src-src.mean())*.36,104,255))
  tex.paste(Image.fromarray(gray).convert('RGB'),(512*x,0))
 output=io.BytesIO();tex.save(output,'JPEG',quality=94)
 return np.array(vs,'<f'),np.array(tri,'<I'),output.getvalue()

def tailor(name,pos,tint,normal):
 x,y,z=pos.T
 if name=='Skin':
  face=(y>1.49)&(abs(x)<.095)&(z>.013)
  def patch(cx,cy,w,h):
   return np.exp(-((abs(x)-cx)/w)**2-((y-cy)/h)**2)*face
  jaw=patch(.042,1.544,.029,.034)+patch(0,1.519,.031,.018)
  cheek=patch(.045,1.594,.024,.018)
  brow=patch(.031,1.627,.023,.012)
  base=pos.copy()
  base[:,0]*=1-.049*np.minimum(jaw,1)+.019*cheek
  base[:,2]+=.0034*cheek+.002*brow+.0021*patch(0,1.52,.033,.02)
  base[:,1]+=.0019*patch(.032,1.554,.02,.014)*np.sign(x)
  tint[:,:3]*=1-np.minimum(1,jaw[:,None])*[.31,.245,.20]-brow[:,None]*.13
  tint[:,:3]+=cheek[:,None]*[.032,-.025,-.029]
  return base
 if name=='eyebrow004':
  pos=pos.copy();pos[:,1]+=.002*(1-abs(x)/.055)
  pos[:,2]+=.0033
 if name=='short04':
  pos=pos.copy();pos[:,1]+=.009*np.maximum(0,(y-1.64)/.1)
  pos[:,0]*=1.035
  tint[:,:3]*=[1.2,1.13,1.07]
 if name=='male_casualsuit05':
  # Soft compression folds at elbows, knees and cuffs.
  weight=np.exp(-((y-.49)/.092)**2)+np.exp(-((y-.18)/.064)**2)+np.exp(-((abs(x)-.36)/.056)**2)
  fold=weight*np.sin(97*y+17*x+11*z)
  pos=pos+normal*(.0038*fold[:,None])
  tint[:,:3]*=(1+.123*fold[:,None])
 return pos

def mantle():
 """Paired stepped shoulder guards, weighted across the split upper arm."""
 verts=[];faces=[]
 for side,joint in ((1,19),(-1,44)):
  for band in range(3):
   for row,(dy,rim) in enumerate(((0,.001),(.009,.005),(.017,0),(.068,-.014),(.077,-.022))):
    for step in range(11):
     angle=(step/10-.5)*np.pi*1.38
     y=1.244+band*.064+dy
     t=(y-1.244)/.205
     rad=.098+rim+.005*band-.046*t**6
     c=np.cos(angle);s=np.sin(angle)
     x=side*(.269-.085*t+c*rad)
     z=.013+s*rad*1.16
     ny=.24+.65*t**4+(-.25 if row==0 else .3 if row==1 else 0)
     n=np.array([side*c,ny,s]);n/=np.linalg.norm(n)
     color=np.array([.54,.4,.265] if row<2 else [.218,.261,.292])*(.95+.046*np.cos(angle*6))
     w=np.clip(.1+1.23*t,0,1)
     verts.append([x,y,z,step/10,row/4,*color,1,*n,joint,joint+1,0,0,w,1-w,0,0])
     if row and step:
      k=len(verts)-1
      tri=[k-12,k-1,k,k-12,k,k-11]
      faces.extend(tri if side>0 else tri[::-1])
 v=np.array(verts,'<f');idx=np.array(faces,'<I')
 assert np.allclose(v[:,16:].sum(1),1) and idx.max()<len(v)
 return v,idx

def courier(surface,v,img):
 """Re-tailor the existing licensed avatar in bind space. Preserve UVs and facial landmarks."""
 if surface=='body':
  # Fit the shoulder seam across the deltoids and taper the jacket at the belt.
  # Restrict changes to the garment, leaving wrists, boots and neckline fixed.
  x,y,z=v[:,:3].copy().T
  edge=np.clip((.34-abs(x))/.09,0,1)
  shoulder=np.exp(-((y-1.38)/.094)**2)*np.clip((abs(x)-.075)/.1,0,1)
  belt=np.exp(-((y-1.065)/.115)**2)*np.clip((.218-abs(x))/.06,0,1)
  v[:,0]+=edge*x*(.058*shoulder-.065*belt)
  v[:,1]+=.009*shoulder*edge
  # Tailor a padded upper back over a gathered waist, fading out
  # before the neck and wrists. Existing skin weights follow the folds.
  torso=np.clip((.205-abs(x))/.085,0,1)
  ease=np.exp(-((y-1.305)/.108)**2)
  seam=np.exp(-((y-1.087)/.058)**2)
  folds=np.sin(103*y+13*x+np.sin(29*x))
  v[:,2]+=torso*np.tanh(z*22)*(.014*ease+.006*folds*seam)
  v[:,0]+=.006*np.tanh(x*26)*seam*folds*edge
  v[:,5:8]*=(1-.09*seam*(1-folds)*edge)[:,None]
  rgb=np.array(img.convert('RGB'))
  for row in range(0,len(rgb),128):
   part=rgb[row:row+128]
   r,g,b=part.astype('f').transpose(2,0,1)
   value=r*.25+g*.60+b*.15
   dye=np.clip((b-r+7)/18,0,1)*np.clip((155-value)/42,0,1)
   # Retain the baked weave, pockets and highlights beneath the dark blue dye.
   cloth=(value*.82+9)[:,:,None]*[.73,.89,1.06]
   part[:]=np.clip(part*(1-dye[:,:,None])+cloth*dye[:,:,None],0,255)
  return Image.fromarray(rgb)
 x,y,z=v[:,:3].copy().T
 cap=np.clip((y-1.637)/.115,0,1)
 back=np.clip((.01-z)/.074,0,1)*np.clip((y-1.49)/.105,0,1)
 # The opacity shell and underlying scalp receive the same swept outline.
 v[:,0]+=cap*(.011-.19*x)+.004*np.sin(94*z+17*y)*back
 v[:,1]-=.023*cap+.051*back*(1-cap)*(.85+.15*np.cos(99*x))
 # Lower the crest and sweep the part over one temple. Keep the facial and
 # eyelid regions untouched. The skin and hair shell use the same warp.
 crown=np.clip((y-1.694)/.09,0,1)
 side=np.clip((abs(x)-.075)/.035,0,1)*np.clip((y-1.61)/.05,0,1)
 sweep=np.exp(-((x+.054)/.056)**2)*np.clip((z-.065)/.048,0,1)
 v[:,0]+=crown*.014-side*x*.13
 v[:,1]-=.021*crown**2+.026*sweep*np.clip((y-1.665)/.045,0,1)
 v[:,2]-=.019*cap+.011*back
 # Keep brow, face and collar landmarks. Trim the bulk behind the ears
 # on both hair shells to bring the rear view closer to the adult reference.
 taper=np.clip((y-1.54)/.09,0,1)*np.clip((.11-z)/.067,0,1)
 v[:,0]*=1-.13*taper*np.clip((abs(x)-.05)/.05,0,1)
 v[:,2]+=.017*taper*np.clip((-z-.012)/.066,0,1)
 # More contour at the cheeks and lower jaw without altering neck seams.
 v[:,0]*=1+.055*np.exp(-((y-1.548)/.025)**2)*np.clip((z-.045)/.048,0,1)
 return img

def trail_atlas(v,indices,img):
 """Paint in bind coordinates so the leather seams follow the licensed skin.
 The existing UV islands, vertex weights, packed texture count and sizes stay intact.
 """
 rgb=np.array(img.convert('RGB'))
 h,w=rgb.shape[:2]
 grain=np.asarray(Image.open('data/leather_red_02_coll1.jpg').convert('L').resize((512,512)),dtype='f')
 grain=(grain-grain.mean())/max(grain.std(),1)
 for tri in indices.reshape(-1,3):
  points=v[tri,:3]

  uv=v[tri,3:5]*[w,h]-.5
  lo=np.maximum(0,np.floor(uv.min(0)).astype(int))
  hi=np.minimum([w,h],np.ceil(uv.max(0)).astype(int)+1)
  if np.any(hi<=lo):continue
  ab=(uv[1:]-uv[0]).T
  if abs(np.linalg.det(ab))<.01:continue
  j,i=np.mgrid[lo[1]:hi[1],lo[0]:hi[0]]
  b,c=np.einsum('ij,jkl->ikl',np.linalg.inv(ab),[i-uv[0,0],j-uv[0,1]])
  inside=(b>=-.001)&(c>=-.001)&(b+c<=1.001)
  if not inside.any():continue
  i,j,b,c=i[inside],j[inside],b[inside],c[inside]
  x,y,z=(points[0]+b[:,None]*(points[1]-points[0])+c[:,None]*(points[2]-points[0])).T
  ax=abs(x)
  raw=rgb[j,i].astype('f')
  l=raw@np.array([.26,.62,.12])
  rough=grain[(y*1720).astype(int)%512,((x+z*.47)*1720).astype(int)%512]
  # Fit the warm vamp, turned cuff and welt over the existing foot shape.
  boot=y<.222
  upper=np.clip(.52+.004*l+.086*rough,.32,1.45)
  upper*=np.where(y<.031,.40,np.where(y<.038,1.26,1))
  upper*=np.where((y>.18)&(y<.205),.69,1)
  upper*=np.where(abs(y-.207)<.0025,1.48,1)
  raw[boot]=upper[boot,None]*[105,69,43]
  # Preserve seams and wrinkles, restrict dye to the garment.
  cloth=(y>.86)&(y<1.48)&(ax<.46)&((ax>.10)|(y<1.36)|(z<.015))
  shade=np.clip(.36+l/54,.40,1.65)
  raw[cloth]=shade[cloth,None]*[40,49,60]
  trousers=(y>=.222)&(y<=.86)&(ax<.31)
  raw[trousers]=np.clip(.19+l[trousers,None]/76,.33,1.36)*[49,48,46]
  # V inset, two shoulder bands and a separate diagonal chest strap.
  inset=(y>1.10)&(y<1.36)&(ax<.093)&(z>.065)
  raw[inset]=np.clip(.62+l[inset,None]/140,.5,1.55)*[50,45,41]
  front=(z>.022)&(y>.98)&(y<1.445)&(ax<.195)
  edge=abs(ax-(.172-.045*(y-1.0)))
  cross=abs(x-.716*(y-1.213))
  band=np.minimum(edge,cross)
  hide=front&(band<.017)
  wear=np.clip(.72+.005*l+.093*rough,.38,1.4)
  wear*=np.where(band>.014,.5,1)
  wear*=.73+.28*np.clip(l/64,0,1)
  # Recess the waist seam and add a narrow placket on the inner jacket.
  hem=cloth&(abs(y-.924)<.011)
  raw[hem]*=.56
  trim=cloth&(z>.06)&(abs(ax-(.031+.14*(y-1.)))<.003)&(y>.94)&(y<1.35)
  raw[trim]=wear[trim,None]*[143,105,68]
  wear*=np.where((abs(band-.012)<.0015)&(np.sin(y*550)>.08),1.7,1)
  raw[hide]=wear[hide,None]*[110,73,44]
  buckle=front&(abs(y-1.115)<.02)&(cross<.029)&((cross>.021)|(abs(y-1.115)>.013))
  raw[buckle]=[169,134,83]
  rgb[j,i]=np.clip(raw,0,255)
 return Image.fromarray(rgb)

def locks(v,indices,img):
 """Solid swept layers piggyback on the courier head atlas and joint.
 Root arc fits inside the existing hair. Tips stop above the pack."""
 rgb=np.asarray(img.convert('RGB'),dtype=float)
 # Find a continuous bright patch for vertex-colour modulation. Keep
 # the licensed original UVs and every existing texel intact.
 lum=np.min(np.asarray(img.convert("RGB").resize((32,32),Image.Resampling.BOX)),axis=2)
 row,col=np.unravel_index(lum[2:-2,2:-2].argmax(),(28,28))
 uv=np.array([col+2.5,row+2.5])/32
 swatch=np.maximum(48,rgb[int(uv[1]*len(rgb)),int(uv[0]*rgb.shape[1])])
 strands=[];tri=[]
 for j,a in enumerate(np.linspace(-1.67,1.67,21)):
  wave=np.sin(j*2.39)
  for k,t in enumerate((0.,.27,.56,.78,1.)):
   angle=a+.19*t+.07*wave*t*t
   reach=.071+.035*np.sin(t*2.64)-.014*t**3
   y=1.707-t*(.19+.011*wave-.037*(a/1.7)**2)
   for side in (-1,0,1):
    b=angle+side*(.132*(1-t**3)+.006)
    r=reach+(.007 if side==0 else 0)+.003*wave
    n=np.array([np.sin(b+side*.38),.46-.85*t,-np.cos(b+side*.38)])
    n/=np.linalg.norm(n)
    shade=(.67+.2*wave+.25*(side==0))*(1-.24*t)
    strands.append([r*np.sin(b),y,-r*np.cos(b),*uv,*(np.array([40,30,24])*shade/swatch),1,*n,73,0,0,0,1,0,0,0])
    if k and side!=-1:
     p=len(v)+len(strands)-1
     tri.extend([p-4,p-3,p,p-4,p,p-1])
 return np.vstack([v,np.asarray(strands,dtype='<f')]),np.r_[indices,np.array(tri,dtype=indices.dtype)]
