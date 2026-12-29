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
