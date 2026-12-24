import numpy as np
from scipy.ndimage import gaussian_filter1d,zoom,distance_transform_edt,gaussian_filter,map_coordinates
from scipy.interpolate import CubicSpline
from PIL import Image,ImageDraw
from math import sin,cos
import json
np.random.seed(59)
N=2001
def noise(n):return zoom(np.random.normal(size=(n,n)).astype('f'),N/n,order=3)
def sat(t):return np.clip(t,0,1)
def smooth(t):
 t=sat(t);return t*t*(3-2*t)
a=np.arange(-1000,1001,dtype='f')
x,y=np.meshgrid(a,a)
def river(y):return 119*np.sin(y*.0071+.6)+58*np.sin(.014*y-.5)+.095*y
def ell(X,Y,w,h):return np.hypot((x-X)/w,(y-Y)/h)
u=noise(18);v=noise(44);q=noise(129);g=noise(370)
d=np.minimum(abs(x-river(y))-26-6*np.sin(y*.025)-3*q-4*v, (ell(-18,711,204,151)-1)*154+6*v+3*q)
land=9+2.6*u+1.08*v+.32*q+.08*g+6*np.sin(x*.005)*np.cos(y*.006)
for X,Y,w,h,H in [(-910,690,268,403,124),(752,801,380,194,121),(857,-369,179,300,101),(-613,-943,273,192,87),(-548,414,230,195,68),(-720,-360,192,202,37),(413,-804,246,217,34),(548,416,155,176,39)]:
 land+=H*np.exp(-ell(X,Y,w,h)**2)
land+=sat((land-17)/58)*(10*u+6*v+2*q+.72*g)
land=np.maximum(land,5+1.1*u)
z=np.where(d>0,1.2+smooth(d/125)*(land-1.2)+np.minimum(3,d*.085),np.maximum(-7,d*.46+1.2))
z-=1.2*(1-smooth(np.abs(d)/11))
sites=[(-350,-186,104,15),(-543,421,86,78),(425,196,85,16),(352,-500,69,14),(-468,-605,64,17),(-339,683,54,12),(648,-127,46,31),(371,653,50,27),(-780,7,52,47)]
for X,Y,R,H in sites:
 a=smooth((ell(X,Y,R,R)-.91)*R/86);z=a*z+(1-a)*H
crossings=[-645,-82,404]
rx=[round(float(river(t))) for t in crossings]
A,B,C=rx
print('crossings',rx)
roads=[
 [(-975,-65),(-780,7),(-559,-51),(-350,-186),(-224,-134),(B-93,-82),(B+93,-82),(265,20),(425,196),(587,92),(648,-127),(905,-178)],
 [(-859,-847),(-645,-721),(-468,-605),(-389,-416),(-350,-186),(-455,26),(-480,184),(-563,276),(-543,421),(-448,538),(-339,683),(-392,958)],
 [(-468,-605),(-320,-541),(A-100,-645),(A+100,-645),(258,-575),(352,-500),(563,-411),(648,-127)],
 [(-543,421),(-362,366),(C-100,404),(C+100,404),(241,353),(425,196),(694,303),(954,442)],
 [(352,-500),(280,-303),(318,-159),(265,20)],
 [(241,353),(296,484),(344,574),(371,653),(614,672)],
 [(-780,7),(-696,140),(-563,276)],
 [(258,-575),(155,-770),(191,-989)],
 [(-339,683),(-244,658),(-205,572),(-222,488),(C-100,404)],
 [(-389,-416),(-582,-390),(-695,-268),(-780,7)],
 [(352,-500),(459,-624),(678,-723),(863,-937)]]
# Split splines at bridge approaches and reserve a straight span
path=Image.new('L',(N,N));draw=ImageDraw.Draw(path);lines=[]
for seq in roads:
 line=[]
 for i in range(len(seq)-1):
  t=np.linspace(0,1,round(np.linalg.norm(np.subtract(*seq[i:i+2]))))
  points=CubicSpline(np.arange(len(seq)),seq)(t+i)
  if seq[i][1]==seq[i+1][1]:points[:,1]=seq[i][1]
  line.extend(points.tolist())
 draw.line([(round(X+1000),round(Y+1000)) for X,Y in line],fill=255,width=1)
 lines.append(line)
rd=distance_transform_edt(np.array(path)==0).astype('f')
z+=(gaussian_filter(z,8)-z)*(1-smooth((rd-4)/10))
for X,Y in zip(rx,crossings):
 weight=1-smooth((ell(X,Y,1,.25)-66)/26)
 z+=(np.where(abs(x-X)<53,np.minimum(1.85,z),2.5)-z)*weight
# Cut the hillside roads into the slopes. Grade-limit their longitudinal profiles.
for it in range(2):
 for line in lines:
  X,Y=np.round(line).astype(int).T+1000
  Z=gaussian_filter1d(z[Y,X],19)
  Z=np.maximum(3,Z)
  for xx,yy in zip(rx,crossings):
   Z[(abs(X-1000-xx)<72)&(abs(Y-1000-yy)<6)]=2.5
  for k in range(1,len(Z)):Z[k]=min(Z[k],Z[k-1]+.28)
  for k in range(len(Z)-2,-1,-1):Z[k]=min(Z[k],Z[k+1]+.28)
  road=np.zeros_like(z)
  road[Y,X]=Z
  dst,idx=distance_transform_edt(road==0,return_indices=True)
  blend=1-smooth((dst-7)/23)
  for xx,yy in zip(rx,crossings):
   blend[(abs(x-xx)<54)&(abs(y-yy)<20)]=0
  z+=blend*(road[tuple(idx)]-z)
# Irrigated plots follow curving bunds, each catchment on its own grade
f=np.zeros_like(x);edges=np.zeros_like(x)
for X,Y,w,h,theta in [(-393,-351,215,102,.21),(-183,109,143,195,.6),(446,-186,137,197,-.3),(502,-593,168,122,.31),(292,134,148,137,-.22),(-489,642,165,102,-.23),(-420,-760,173,105,.5),(-668,76,126,104,.1)]:
 dx=x-X;dy=y-Y
 b=dx*cos(theta)+dy*sin(theta)+6*np.sin(.023*y)+1.1*v
 c=dy*cos(theta)-dx*sin(theta)+15*np.sin(.016*x)+.054*b+1.4*v
 mask=(np.hypot(b/w,c/h)<1+.05*u)&(d>42)&(rd>5)
 for sx,sy,r,_ in sites:mask&=ell(sx,sy,r,r)>1.01
 border=np.minimum(abs((b+36)%72-36),abs((c+13)%26-13))
 f[mask]=1+((np.floor(b/72)+3*np.floor(c/26))%6)[mask]
 edges[mask]=smooth((2.2-border[mask])/1.65)
 z[mask]+=((np.round(z/1.3)*1.3-z)*.74+.29*edges)[mask]
for X,Y in zip(rx,crossings):
 mask=(1-smooth((abs(y-Y)-6)/10))*(1-smooth((abs(x-X)-63)/17))*smooth((abs(x-X)-42)/10)
 z+=(2.5-z)*mask
z=gaussian_filter(z,1.15)
shade=.77+.085*v+.065*q+.073*g+.046*noise(1084)+.018*np.random.randn(N,N)
slope=np.hypot(*np.gradient(z))
rgb=np.zeros((N,N,3),dtype='f')
def layer(k,col):
 global rgb
 if isinstance(k,np.ndarray):k=k[:,:,None]
 rgb[:]=rgb*(1-k)+k*np.array(col)
layer(1,[137,145,79]);layer(smooth((u+.6*v+.25*q+1)/2),[185,155,103]);layer(smooth((v-u+.35*g+1)/3),[89,119,68])
layer(smooth((slope-.22)*3+.12*q),[135,118,101]);layer(1-smooth((d-3-q*3)/20),[216,189,142])
for i,col in enumerate([[143,154,64],[200,167,77],[111,140,57],[183,137,90],[178,179,82],[105,129,70]]):layer(f==i+1,col)
layer(edges,[99,99,52])
for X,Y,R,H in sites:layer(.78*(1-smooth((ell(X,Y,R,R)-.53)/.52+.05*q)),[191,153,107])
layer(1-smooth((rd+.43*g+.42*q-3.4)/2.3),[222,180,125]);layer(.26*(1-smooth((abs(rd-2)-.27)/.72)),[154,118,83])
shade+=.061*(f>0)*np.sin(.9*x+v)
Image.fromarray(np.uint8(np.clip(rgb*shade[:,:,None],0,255))[::-1]).save('Soil.png')
np.savez('basin.npz',z=z[::4,::4],rd=rd[::4,::4],f=f[::4,::4],d=d[::4,::4],u=u[::4,::4],v=v[::4,::4],slope=slope[::4,::4])
json.dump([sites,list(zip(rx,crossings))],open('sites.json','w'))
for l in lines:
 X,Y=np.round(l).astype(int).T+1000
 Z=z[Y,X].copy()
 for xx,yy in zip(rx,crossings):Z[(np.abs(X-1000-xx)<58)&(abs(Y-1000-yy)<5)]=2.55
 print('road',round(Z.min(),1),round(np.max(abs(Z[:-16]-Z[16:]))/16,2))
print(z.min(),z.max())
