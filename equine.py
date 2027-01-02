"""Rest-space sculpt of the original Mare skin. All changes are offline."""
import numpy as np

def fit(pos,norm,tint,mat,idx):
 p=pos.copy();x,y,z=pos.T
 def bell(a,b,r):return np.exp(-((a-b)/r)**2)
 def ramp(a,b,r):return np.clip((a-b)/r,0,1)
 # A wider jaw below the cheekbone, narrower throat, fuller poll.
 cheek=bell(z,1.305,.165)*bell(y,1.70,.15)
 p[:,0]*=1+.235*cheek-.105*bell(z,1,.17)*bell(y,1.59,.21)
 p[:,1]-=.068*cheek*ramp(1.82-y,0,.14)
 # Match bridle, forelock and eye contours to the elongated poll.
 mask=bell(y,1.72,.36)*ramp(z,.95,.28)
 p[:,2]+=.067*mask
 p[:,1]+=.039*mask-.042*ramp(z,1.46,.18)
 if mat=='Field.Iris':
  p[:,1]=1.783+(p[:,1]-1.783)*.69
  tint[y>1.776,:3]=[.55,.50,.42]
 if mat=='Field.Bay':
  # Warm narrow blaze and darker muzzle, model space across UV seams.
  blaze=bell(x,.043,.044)*ramp(z,1.32,.21)*ramp(y,1.55,.1)
  tint[:,:3]+=(blaze*.35)[:,None]
  p[:,1]+=.036*bell(z,.923,.184)*ramp(y,1.46,.28)
  p[:,0]*=1-.092*bell(z,1.479,.118)*ramp(y,1.36,.14)
  # Separate the crest of the hip and the muscular shoulder, taper the
  # barrel below the saddle, keep the underside of the hooves unchanged.
  hip=bell(z,-.681,.214)*bell(y,1.21,.36)
  shoulder=bell(z,.576,.21)*bell(y,1.19,.36)
  flank=bell(z,-.356,.15)*bell(y,1.16,.19)
  p[:,0]*=1+.089*hip+.072*shoulder-.139*flank
  p[:,1]+=.047*bell(z,-.65,.214)*ramp(y,1.20,.31)
  p[:,1]+=.034*bell(z,.42,.21)*ramp(y,1.28,.23)
  p[:,2]+=.082*bell(z,-.98,.15)*bell(y,1.02,.18)
  # Dark stockings, shaded jaw and warm copper dapples.
  coat=.34+.51*ramp(y,.26,.49)+.115*shoulder+.062*hip-.143*flank
  coat-=.39*ramp(z,1.39,.245)+.18*bell(z,1.18,.11)*bell(y,1.77,.15)
  # Coat shading follows the shoulder plane and the curve of the haunch.
  ridge=bell(z,.56-.24*(y-1.18),.14)*bell(y,1.19,.27)
  glute=bell(z,-.75+.48*(y-1.18),.17)*bell(y,1.25,.26)
  p[:,0]*=1+.051*ridge+.047*glute
  coat+=.085*ridge+.078*glute-.085*bell(z,.37,.066)*bell(y,1.14,.22)
  coat+=.027*np.sin(z*41+y*7)*np.sin(y*33+x*11)
  tint[:,:3]*=coat[:,None]*[.88,.86,.80]
 if mat=='Field.Ironwood':
  tail=ramp(-z,1,.16)
  # Taper the tail fan towards the dock and preserve its trailing sweep.
  p[:,0]*=1+(.46+.58*ramp(1.03-y,0,.69))*tail
  p[:,0]+=.058*tail*np.sin(y*4.9)
  p[:,2]-=.11*tail*bell(y,.39,.4)
 # Refine the neck and chest silhouette across the coat and matching tack.
 crest=bell(z,.94,.28)*bell(y,1.72,.29)
 p[:,0]*=1-.12*crest
 p[:,2]-=.054*crest
 p[:,1]+=.038*crest
 if mat=='Field.Bay':
  # Draw the underside of the flank inward. Keep the shoulder and hoof anchors.
  flank=bell(z,-.27,.27)*bell(y,.82,.17)
  p[:,1]+=.066*flank
  p[:,0]*=1-.09*flank
  tint[:,:3]*=(.94+.14*bell(y,1.39,.24))[:,None]
 # Lift the poll and draw the muzzle back, including tack and eye surfaces.
 arch=ramp(y,1.28,.47)*ramp(z,.51,.71)
 p[:,1]+=.122*arch
 p[:,2]-=.085*arch+.085*ramp(z,1.41,.31)
 # Round the cheek behind the nose bridge. The contour flows through
 # the poll without moving the eye to the top of the head.
 p[:,1]-=.067*ramp(y,1.18,.2)*bell(z,1.275,.102)*ramp(1.84-p[:,1],0,.14)
 # Shape the head on a sloping axis instead of vertical cross-sections.
 # Carry the leather and metal fittings along the same curve. Preserve
 # the foremost plane of the nose and all lower limb vertices.
 face=ramp(z,1.25,.27)*ramp(y,1.18,.17)
 along=np.clip((z-1.38)/.28,0,1)
 mid=1.80-.28*along
 underside=np.clip((mid-p[:,1])/.16,0,1)
 p[:,2]-=face*underside*(.041+.011*bell(z,1.55,.069))
 p[:,1]+=face*(.045*bell(z,1.49,.068)*underside-.025*along)
 p[:,0]*=1+face*(.055+.045*bell(z,1.58,.07))
 if mat=='Field.Bay':
  # Soft, dark nostril and muzzle shading anchored to the skin.
  nose=bell(z,1.619,.022)*bell(p[:,1],1.52,.046)*ramp(abs(x),.049,.03)
  tint[:,:3]*=(1-.74*nose)[:,None]
 # Smooth displaced surface normals, retaining UV seams.
 faces=idx.reshape(-1,3);a,b,c=p[faces].transpose(1,0,2)
 ns=np.cross(b-a,c-a)
 out=np.zeros_like(p)
 for j in range(3):np.add.at(out,faces[:,j],ns)
 mag=np.linalg.norm(out,axis=1)
 out/=np.maximum(1e-10,mag[:,None])
 out[(out*norm).sum(1)<0]*=-1
 out[mag<1e-8]=norm[mag<1e-8]
 return p,out,np.clip(tint,0,1)

def blanket():
 """One fitted saddle textile with two jacquard borders, on the Back joint."""
 import io
 from PIL import Image
 v=[];f=[]
 for i,a in enumerate(np.linspace(-1.58,1.58,25)):
  for j,z in enumerate(np.linspace(-.415,.368,13)):
   x=.392*np.sin(a)
   y=1.133+.43*np.cos(a)+.046*(z/.42)**2
   skirt=np.clip((abs(a)-.8)/.78,0,1)
   ruffle=.008*np.sin(z*24+a)*skirt
   y-=skirt*(.132-.098*(z/.42)**2)
   x+=(.008+ruffle)*np.sin(a)
   tone=1-.18*skirt+.06*np.cos(z*24+a)
   v.append([x,y,z,i/24,j/12,tone,tone,tone,1,np.sin(a),np.cos(a),0,1,0,0,0,1,0,0,0])
   if i*j:
    k=len(v)-1;f.extend([k-14,k-13,k,k-14,k,k-1])
 y,x=np.mgrid[:256,:512];d=np.minimum(np.minimum(x,511-x),np.minimum(y,255-y))
 c=np.where((d<6)[:,:,None],[54,29,19],[35,63,72])
 c[(d==8)|(d==11)|(d==26)|(d==29)]=[185,151,94]
 c[(d>11)&(d<26)&(abs((x+y)%14-7)+abs((x-y)%14-7)<6)]=[173,102,59]
 # Bias-quilted indigo cloth with folded bronze selvedge. Keep the
 # existing shared atlas. Weave and seam occlusion are baked albedo.
 diamond=np.minimum(abs((x+y)%26-13),abs((x-y)%26-13))
 relief=np.where(diamond==0,-17,np.where(diamond==1,9,0))
 c=c+np.where(d>30,relief+3*np.cos(x*2.3)*np.cos(y*2.1),0)[:,:,None]
 c=np.clip(c+np.random.default_rng(922).normal(0,5,(256,512,1)),0,255)
 buf=io.BytesIO();Image.fromarray(c.astype('B')).save(buf,'PNG')
 return np.array(v,'<f'),np.array(f,'<I'),buf.getvalue()

def saddle(keys,inv):
 """Two-link seated pose adjustment. Preserve each authored thigh and shin length."""
 import gait
 bind=np.linalg.inv(inv)[:,:3,3]
 poses=np.frombuffer(b''.join(keys),'<f').reshape(len(keys),80,3,4).copy()
 for pose in poses:
  for side,hip in [(1,2),(-1,8)]:
   def pt(i):return pose[i]@np.r_[bind[i],1.]
   for root,goal in [(hip,[side*.458,.34,.167]),(hip+2,[side*.485,-.082,.08])]:
    origin=pt(root)
    bone=pt(root+2)-origin
    rotation=gait.align(bone.copy(),np.asarray(goal)-origin)
    indices=slice(root,hip+5)
    pose[indices,:,3]=(pose[indices,:,3]-origin)@rotation.T+origin
    pose[indices,:,:3]=rotation@pose[indices,:,:3]
    assert abs(np.linalg.norm(pt(root+2)-origin)-np.linalg.norm(bone))<1e-5
   # Keep boots upright instead of inheriting the spread of both parent bones.
   foot=hip+4
   ankle=pt(foot)
   pose[foot,:,:3]=np.eye(3)
   pose[foot,:,3]=ankle-bind[foot]
   assert side*ankle[0]>.46
 return poses

def contacts(pose,inv,phase,trot,elephant):
 """Offline four-foot plant/swing curves. No runtime bone solve."""
 from gait import align
 points=np.linalg.inv(inv)[:,:3,3]
 roots=[15,18,21,24] if elephant else [6,9,12,15]
 period,planted=(3.05,.4375) if elephant else (5.2,.1875) if trot else (2.4,.375)
 for j,root in enumerate(roots):
  shift=(0,.375,.125,.5)[j] if trot else (0,.25,.5,.75)[j]
  u=(phase+shift)%1
  hip,knee,ankle=points[root:root+3]
  reach=planted*period*.5
  if u<=planted:
   offset=reach-period*u
   lift=0
  else:
   t=(u-planted)/(1-planted)
   offset=-reach*np.cos(np.pi*t)
   lift=(.15 if elephant else .29 if trot else .165)*np.sin(np.pi*t)**2
  end=ankle+np.array([0.,lift-(.016 if elephant else 0),offset])
  base=pose[root]@np.r_[hip,1.]
  # Lift and advance the shoulder slightly to keep bent legs within reach.
  a,b=np.linalg.norm(knee-hip),np.linalg.norm(ankle-knee)
  delta=end-base
  length=np.linalg.norm(delta)
  axis=delta/length
  length=min(a+b-.004,length)
  base=end-axis*length
  side=np.array([0.,-axis[2],axis[1]])*(1 if j%2==0 else -1)
  side/=np.linalg.norm(side)
  along=(a*a-b*b+length*length)/(2*length)
  mid=base+along*axis+side*np.sqrt(max(0,a*a-along*along))
  for k,origin,target,start,finish in [(root,hip,knee,base,mid),(root+1,knee,ankle,mid,end)]:
   rot=align(target-origin,finish-start)
   pose[k,:,:3]=rot;pose[k,:,3]=start-rot@origin
   assert abs(np.linalg.norm(finish-start)-np.linalg.norm(target-origin))<.0001
  pose[root+2,:,:3]=np.eye(3);pose[root+2,:,3]=end-ankle

def drape():
 """One continuous quilt across the Tusker's broad back, in bind space."""
 from PIL import Image
 import io
 verts=[];faces=[]
 for j,t in enumerate(np.linspace(-1.54,1.54,33)):
  for k,z in enumerate(np.linspace(-.85,.86,17)):
   tuck=1-.086*z*z
   x=.875*np.sin(t)*tuck
   y=1.705+1.065*np.cos(t)*tuck+.012*np.cos(z*16)*abs(np.sin(t))
   edge=abs(np.sin(t))**6
   x+=np.sin(t)*edge*(.014+.013*np.cos(17*z))
   y-=edge*(.156*(1-z*z)+.022*np.cos(17*z))
   verts.append([x,y,z,j/32,k/16,1,1,1,1,np.sin(t),np.cos(t),0,1,0,0,0,1,0,0,0])
   if j*k:
    n=len(verts)-1;faces.extend((n-18,n-17,n,n-18,n,n-1))
 y,x=np.mgrid[:256,:512];d=np.minimum(np.minimum(x,511-x),np.minimum(y,255-y))
 a=np.where((d<5)[:,:,None],[82,43,26],[128,47,38])
 a[(d==7)|(d==10)|(d==27)|(d==29)]=[218,193,146]
 a[(d>11)&(d<26)&(abs((x+y)%16-8)+abs((x-y)%16-8)<6)]=[205,163,105]
 # Repeating cream lozenges on a woven madder field, reinforced hem.
 u=abs((x+8)%64-32);v=abs((y+10)%64-32)
 seam=abs(u+v-22)
 a[(seam<2)&(d>30)]=[174,97,62]
 a[(u+v<6)&(d>30)]=[224,193,136]
 a=a+(4*np.cos(2.15*x)*np.cos(2*y)+7*np.sin(y*.22))[:,:,None]
 a=np.clip(a+np.random.default_rng(440).normal(0,4,(256,512,1)),0,255)
 out=io.BytesIO();Image.fromarray(a.astype('B')).save(out,'PNG')
 return np.array(verts,'<f'),np.array(faces,'<I'),out.getvalue()

def mane():
 """Tapered side locks bound to the animated crest. Shared opaque batch."""
 vertices=[];faces=[]
 for side in (-1,1):
  for j,z in enumerate(np.linspace(.52,1.195,15)):
   wave=np.sin(j*2.48+side)
   high=np.interp(z,[.52,.68,.9,1.08,1.195],[1.758,1.835,1.93,1.985,2.01])
   high+=.122*np.clip((z-.51)/.71,0,1)
   wide=np.interp(z,[.52,.71,.97,1.195],[.18,.218,.155,.122])
   for k,t in enumerate([0,.18,.55,1.]):
    x=side*(.018+wide*np.sin(1.55*t**.73))
    y=high+.024-(.24+.047*wave+.036*side)*t
    contour=np.exp(-((z-.94)/.28)**2-((y-1.72)/.29)**2)
    x*=1-.12*contour
    y+=.038*contour
    bend=z-.145*t**1.35+.017*wave*t-.054*contour
    for n in range(3):
     w=(n-1)*(.044-.042*t**2)
     tone=(1+.14*wave)*(.69 if n!=1 else 1)
     vertices.append([x+(.018*side if n==1 else 0),y,bend+w,0,0,.133*tone,.091*tone,.069*tone,1,side*.85,.45,(n-1)*.31,2,0,0,0,1,0,0,0])
     if k and n:
      a=len(vertices)-1
      quad=[a-4,a-1,a,a-4,a,a-3]
      faces.extend(quad if side<0 else quad[::-1])
 # Separate tapered sweeps around the original skinned Tail joint. The
 # tips follow its delayed animation and never affect the four hoof tracks.
 for j in range(14):
  phase=2*np.pi*j/14
  for k,t in enumerate((0,.18,.38,.62,.8,1)):
   y=1.30-t*(.94+.104*np.sin(phase*3+.56))
   z=np.interp(y,[.2,.41,.67,1.06,1.30],[-1.31,-1.29,-1.20,-1.105,-1.026])
   a=phase+.56*t
   radius=.057+.058*np.sin(np.pi*t)-.031*t
   for side in (-1,0,1):
    b=a+side*(.30*(1-t**3)+.009)
    r=radius+(.012 if side==0 else 0)
    shade=(.8+.18*np.sin(phase*5)+.24*(side==0))*(1-.28*t)
    vertices.append([r*np.sin(b)+.047*np.sin(5*y)*t,y,z-r*.66*np.cos(b),0,0,.19*shade,.126*shade,.085*shade,1,np.sin(b),0,-np.cos(b),4,0,0,0,1,0,0,0])
    if k and side!=-1:
     p=len(vertices)-1;faces.extend([p-4,p-3,p,p-4,p,p-1])
 # Contoured saddle skirts with repoussé bosses. Same animated Back
 # joint as the saddlecloth, sharing the mane batch and white swatch.
 for side in (-1,1):
  def panel(z0,y0,w,h,depth,rings,n=16):
   for j,(rad,rise,tone) in enumerate(rings):
    for i in range(n+1):
     a=2*np.pi*i/n
     sn,cs=np.sin(a),np.cos(a)
     z=z0+w*rad*cs
     y=y0+h*rad*sn
     x=.417-.94*(y-1.13)**2+rise+depth
     normal=np.array([side,1.88*(y-1.13)+.4*rad*sn,.4*rad*cs])
     normal/=np.linalg.norm(normal)
     vertices.append([side*x,y,z,0,0,*(np.array(tone)/255),1,*normal,1,0,0,0,1,0,0,0])
     if i and j:
      k=len(vertices)-1
      face=[k-n-2,k-1,k,k-n-2,k,k-n-1]
      faces.extend(face if side<0 else face[::-1])
  panel(-.21,1.264,.154,.218,0,[(1,0,[57,32,19]),(.945,.008,[177,124,69]),(.90,.009,[64,36,22]),(.81,.011,[100,57,32]),(.46,.019,[114,70,40]),(.001,.022,[73,41,24])])
  panel(-.21,1.248,.055,.055,.024,[(1,0,[59,36,18]),(.83,.007,[196,151,83]),(.69,.005,[107,64,32]),(.47,.01,[175,128,66]),(.001,.019,[214,172,99])],12)
 return np.array(vertices,'<f'),np.array(faces,'<I')
