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
look=int(sys.argv[2]) if len(sys.argv)>2 else 0
assert 0<=look<3
pts=[];tris=[]
def palette(c):
    if not look:return c
    if c in (0x214f50,0x284d4a,0x1e4445,0x343f45):return [0,0x34442e,0x532544][look]
    if c in (0xa6431d,0x993c1c):return [0,0x77532b,0x255274][look]
    if c in (0x923615,0xb14520,0xce5d24,0xaa3c18,0xca5422,0x953414,0x97381c):
        return [0,0x747247 if c%2 else 0x4d5230,0xe1b765 if c%2 else 0xedcf91][look]
    if c==0x9e805f:return [0,0x52462f,0x503544][look]
    return c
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
    pts.append((x*.107,(y+8.22)*.107,(z-.25)*.107,palette(color),b,c,w))
    return len(pts)-1
def face(a,b,c,d):tris.extend([(a,b,c),(a,c,d)])
for name in ['helper-tights','helper-skirt','body','helper-l-eye','helper-r-eye']:
    cache={}
    for quad in g[name]:
        X,Y,Z=v[quad].mean(0)
        if name=='body' and not (Y>5.78 or abs(X)>3.85):continue
        if name=='helper-skirt' and Y< [-1.94,-1.15,-2.53][look]-.48:continue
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
                    y=max(y,[-1.94,-1.15,-2.53][look])
                    x*=1.06;z=(z-.21)*1.13+.21
                    color=0x214f50 if y<.86 else 0x993c1c
                    if y< [-1.68,-.91,-2.29][look] or 1.25<y<1.52:color=0xc49047
                elif 'eye' in name:
                    color=0x261909 if (a-.31)**2+(y-7.28)**2<.0049 and z>1.27 else 0xccaa8b
                elif y>5.8 and (z<.03 or (6.13<y<6.57 and z>.85) or (6.7<y<6.92 and z>1.28)):color=0x291e18
                if name=='body' and y>5.78:
                    if 7.36<y<7.49 and .11<a<.56 and z>1.23:color=0x301912
                    if 6.56<y<6.74 and a<.25 and z>1.29:color=0x823931
                    if look==1 and color==0x291e18 and y<6.64 and z>.8:color=0x744333
                    if color==0xa76140 and z>1.13 and a<.5:color=0xb4704c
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
            r=[1.02,.9,1.06][look]+.115*math.sin(u)-max(0,k-3)*.18+.02*math.cos(t*3)
            if k==6:r*=1-row/6
            h=7.71+k*[.173,.151,.191][look]-.17*math.cos(u)+.135*math.sin(t+.9*k)+.08*math.sin(2*t)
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
            else:x,y,z=(2.02-.17*u)*math.sin(t*math.tau),.68+.92*u+.12*math.sin(t*math.tau),.18+1.62*math.cos(t*math.tau)
            n=vertex(x,y,z,0xe3b05e if i in (1,9) else 0xa6431d,0)
            if j*i:face(n-12,n-11,n,n-1)
# Lamellar vest with highlighted rows, brass borders and stitched linen.
for j in range(34 if look!=1 else 0):
    u=j/33
    for i in range(65):
        t=i*math.tau/64
        r=1.76+.29*u+.032*(j%4)
        x=r*math.sin(t)
        z=.37+(1.53+.13*u+.025*(j%4))*math.cos(t)
        y=1.59+3.52*u+.13*math.sin(t)**2
        col=0xb9813b if j in (0,1,31,32) or i%16==0 else (0x20282b if j%4==0 or i%5==0 else 0x43505a)
        if look==2 and col==0x43505a:col=0x865724
        n=vertex(x,y,z,col,0)
        if j*i:face(n-66,n-65,n,n-1)
# Tailored drape, contrasting seams, folded collar, and a crest for the court.
for j in range(13):
    for k in range(49):
        a=k*math.tau/48;f=j/12
        r=.85+f*(1.42 if look==2 else 1.16)
        n=vertex(r*math.sin(a),6.13-f*1.17+.11*math.cos(2*a),.36+r*.695*math.cos(a),
                 0xc2954c if j in (2,11) else 0x214f50,0)
        if j*k:face(n-50,n-49,n,n-1)
# Close the neck with an overlapping ring. Clasp at the top of the wrap.
for j in range(9):
    for k in range(33):
        a=k*math.tau/32;r=.91+.055*math.sin(j*math.pi/8)
        n=vertex(r*math.sin(a),5.78+j*.052,.36+.95*r*math.cos(a),0xb9813b if j in (1,7) else 0x214f50,0)
        if j*k:face(n-34,n-33,n,n-1)
if look:
    for j in range(31):
        for k in range(21):
            t=j/30;u=k/20
            w=(1.96+.46*t) if look==2 else .68
            x=(2*u-1)*w if look==2 else 1.42-2.46*t+u*.62
            z=-1.55-.46*t+.22*math.sin(20*u+t*2)+.23*(x/2)**2
            n=vertex(x,5.39-t*(7.7 if look==2 else 4.2),z,0xe3b05e if k in (1,19) or j==29 else 0x993c1c,0)
            if j*k:face(n-22,n-21,n,n-1)
if look==2:
    for j in range(21):
        for k in range(7):
            t=j/20;u=k/6
            n=vertex(.48+t*.47+(u-.5)*.44*math.sin(t*3.14),7.94+t*1.48,1.76-.52*t+.14*math.sin(u*3.14),0xf1bd43 if k==3 else 0x147587,0)
            if j*k:face(n-8,n-7,n,n-1)
with open('Assets/Resources/'+['Guard','Ranger','Court'][look]+'.bytes','wb') as f:
    f.write(struct.pack('<ii',len(pts),len(tris)))
    for p in pts:f.write(struct.pack('<fffIBBf',*p))
    for tri in tris:f.write(struct.pack('<HHH',*tri))
print(len(pts),len(tris))
if look:sys.exit(0)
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
