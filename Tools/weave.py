import sys,struct,hashlib,math
assert hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest()=="8e761e6624b8f54536409135d1636da63b32486a90d4897f84e121d144f6fb4c"
import numpy as np
v=[];g={}
for l in open(sys.argv[1]):
 if l.startswith('v '):v.append(list(map(float,l.split()[1:])))
 if l.startswith('g '):a=l.split()[1];g.setdefault(a,[])
 if l.startswith('f '):g[a].append([int(i.split('/')[0])-1 for i in l.split()[1:]])
v=np.array(v)
# All coordinates in the source A pose. Two-joint weights, fitted textile
# silhouette and layered head cloth authored here for the game.
pts=[];tris=[]
def vertex(x,y,z,color,group=None):
    a=abs(x); s=int(x>0)
    if group is not None: b=c=group;w=1
    elif y>0 and a>max(1.84,3.95-y*.54):
        b,c=3+s,7+s
        w=np.clip((y-3.15)/.74,0,1)
        if y>4.7 and a<2.3:b,c,w=3+s,0,np.clip((a-1.72)/.52,0,1)
    elif y<.8:
        b,c=1+s,5+s;w=np.clip((y+4.15)/.9,0,1)
        if y>-.6:b,c,w=1+s,0,np.clip((.82-y)/1.4,0,1)
    else:b=c=0;w=1
    pts.append((x*.107,(y+8.22)*.107,(z-.25)*.107,color,b,c,w))
    return len(pts)-1
def face(a,b,c,d):tris.extend([(a,b,c),(a,c,d)])
for name in ['helper-tights','helper-skirt','body','helper-l-eye','helper-r-eye']:
    cache={}
    for quad in g[name]:
        X,Y,Z=v[quad].mean(0)
        if name=='body' and not (Y>5.78 or abs(X)>3.85):continue
        if name=='helper-skirt' and Y< -1.94:continue
        indices=[]
        for i in quad:
            if i not in cache:
                x,y,z=v[i];a=abs(x)
                color=0xa76140
                if name=='helper-tights':
                    color=0x363638 if y>1.1 else 0x9e805f
                    if a>2.29:color=0x693426 if y<3.1 else 0x1e4445
                    elif y<-4.9:color=0x4e3023
                    elif y>1.15:
                        x*=1.1;z=(z-.32)*.91+.32
                        color=0x343f45 if y<4.7 else 0x284d4a
                        if y>4.8:color=0x214f50
                    if y<0:
                        x*=1.025;z+=.045*math.sin(17*x)
                elif name=='helper-skirt':
                    x*=1.06;z=(z-.21)*1.13+.21
                    color=0x214f50 if y<.86 else 0x993c1c
                    if y< -1.68 or 1.25<y<1.52:color=0xc49047
                elif 'eye' in name:color=0x271e18 if z>1.36 else 0xbca893
                elif y>5.8 and (z<.03 or (6.13<y<6.57 and z>.85) or (6.7<y<6.92 and z>1.28)):color=0x291e18
                cache[i]=vertex(x,y,z,color)
            indices.append(cache[i])
        face(*indices)
# Folded bands use slanted elliptical cross sections with irregular hems.
for k in range(7):
    start=len(pts)
    for row in range(7):
        for j in range(48):
            t=j*math.pi/24
            u=row/6*math.pi
            r=1.02+.115*math.sin(u)-max(0,k-3)*.18+.02*math.cos(t*3)
            if k==6:r*=1-row/6
            h=7.67+k*.173-.17*math.cos(u)+.135*math.sin(t+.9*k)+.08*math.sin(2*t)
            vertex(r*math.sin(t),h,.51+r*1.17*math.cos(t),[0x923615,0xb14520,0xce5d24,0xaa3c18,0xca5422,0x953414,0x97381c][k],0)
            if row:
                a=start+row*48+j;b=a+1 if j<47 else a-47
                face(a-48,b-48,b,a)
# Woven diagonal belt and long scarf falling down the back.
for sash in [False,True]:
    start=len(pts)
    for j in range(33):
        t=j/32
        for i in range(11):
            u=i/10
            if sash:x,y,z=-1.05+.87*t+.54*u,5.53-t*5.8,-1.42-.29*t-.095*math.sin(u*11+t*7)
            else:x,y,z=2.15*math.sin(t*math.tau),.54+1.18*u+.12*math.sin(t*math.tau),.18+1.62*math.cos(t*math.tau)
            n=vertex(x,y,z,0xe3b05e if i in (1,9) else 0xa6431d,0)
            if j*i:face(n-12,n-11,n,n-1)
# Lamellar vest with highlighted rows, brass borders and stitched linen.
for j in range(34):
    u=j/33
    for i in range(65):
        t=i*math.tau/64
        r=1.76+.29*u+.032*(j%4)
        x=r*math.sin(t)
        z=.37+(1.53+.13*u+.025*(j%4))*math.cos(t)
        y=1.59+3.52*u+.13*math.sin(t)**2
        col=0xb9813b if j in (0,1,31,32) or i%16==0 else (0x20282b if j%4==0 or i%5==0 else 0x43505a)
        n=vertex(x,y,z,col,0)
        if j*i:face(n-66,n-65,n,n-1)
with open('Assets/Resources/Guard.bytes','wb') as f:
    f.write(struct.pack('<ii',len(pts),len(tris)))
    for p in pts:f.write(struct.pack('<fffIBBf',*p))
    for tri in tris:f.write(struct.pack('<HHH',*tri))
print(len(pts),len(tris))
# Cluster distant vertices in rest space for a second skinned mesh.
buckets={};small=[];idx=[]
for p in pts:
    key=tuple(round(n/.045) for n in p[:3])
    if key not in buckets:buckets[key]=len(small);small.append(p)
    idx.append(buckets[key])
reduced=set()
for a,b,c in tris:
    q=idx[a],idx[b],idx[c]
    if len(set(q))==3:reduced.add(q)
with open('Assets/Resources/Scout.bytes','wb') as f:
    f.write(struct.pack('<ii',len(small),len(reduced)))
    for p in small:f.write(struct.pack('<fffIBBf',*p))
    for tri in sorted(reduced):f.write(struct.pack('<HHH',*tri))
print(len(small),len(reduced))
