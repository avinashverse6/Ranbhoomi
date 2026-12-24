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
# silhouette and layered travel clothing authored here for the game.
look=int(sys.argv[2]) if len(sys.argv)>2 else 0
assert 0<=look<3
pts=[];tris=[]
# Adult cast. A common topology retains the weighted joints, with individual
# jaw, cheek, brow, nose and chin shapes in object space.
skin=[0x925238,0xb47753,0x693929][look]
cloth=[0x324858,0x476754,0x873f2d][look]
lining=[0xc2854d,0xacc4ac,0xdfb777][look]
hair=[0x1e1718,0x24171a,0x383437][look]
def shade(c,k):
    return sum(max(0,min(255,round((c>>i&255)*k)))<<i for i in (0,8,16))
def palette(c):
    return {0x214f50:cloth,0x284d4a:cloth,0x343f45:cloth,0x1e4445:shade(cloth,.85),
            0x9e805f:[0x47423c,0x2f3237,0x665246][look],0x693426:shade(cloth,1.15),
            0xc49047:lining,0xa76140:skin}.get(c,c)
def sculpt(x,y,z):
    a=abs(x)
    jaw=math.exp(-((y-6.54)/.46)**2)
    nose=math.exp(-((y-7.04)/.24)**2-(x/.158)**2)
    cheek=math.exp(-((y-7.09)/.32)**2-((a-.41)/.29)**2)
    mouth=math.exp(-((y-6.65)/.14)**2-(x/.27)**2)
    if z>1:
        z+=nose*[.068,-.04,.012][look]+cheek*[.005,.068,.034][look]+mouth*[-.027,.026,.046][look]
        x*=1+nose*[-.15,-.04,.38][look]+mouth*[.09,-.03,.18][look]
        y+=cheek*[.024,.056,-.021][look]
    return (x*([.985,.926,1.058][look]+jaw*[.118,-.078,.046][look]),7.4+(y-7.4)*[1.034,.97,1.012][look],z)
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
    if y>6.13 and abs(x)<1.65 and group!=0:
        b=c=9;w=1
    elif group==0 and y>6.24:b=c=9;w=1
    elif b==0 and c==0 and y>1.5:
        b,c,w=10,0,min(1,(y-1.5)*.36)
    width=1+min(1,max(0,(5.98-y)*2))*[.01,-.106,.13][look]
    depth=1+min(1,max(0,(5.98-y)*2))*[.018,-.085,.114][look]
    pts.append((x*.107*width,(y+8.22)*[.107,.102,.11][look],(z-.25)*.107*depth,palette(color),b,c,w))
    return len(pts)-1
def face(a,b,c,d):tris.extend([(a,b,c),(a,c,d)])
for name in ['helper-tights','helper-skirt','body','helper-l-eye','helper-r-eye']:
    cache={}
    for quad in g[name]:
        X,Y,Z=v[quad].mean(0)
        if name=='body' and not (Y>5.78 or abs(X)>3.85):continue
        if name=='helper-skirt':continue
        indices=[]
        for i in quad:
            if i not in cache:
                x,y,z=v[i];a=abs(x)
                color=0xa76140
                if name=='helper-tights':
                    color=0x363638 if y>1.1 else 0x9e805f
                    if a>2.29 and y>0:color=0x693426 if y<3.1 else 0x1e4445
                    elif y<-4.9:color=0x4e3023
                    elif y>1.15:
                        x*=1.1;z=(z-.32)*.91+.32
                        color=0x343f45 if y<4.7 else 0x284d4a
                        if y>4.8:color=0x214f50
                    if y<0:
                        x*=.9 if y> -2.3 else 1
                        z+=.045*math.sin(17*x)
                        if y> -2.45:z=.22+(z-.22)*.78
                        if -5.33<y<-4.87:color=0x7f5035
                        if y<-7.94:color=0x241d19
                elif 'eye' in name:
                    dist=(a-.31)**2+(y-7.275)**2
                    color=0x22150c if dist<.0052 and z>1.3 else 0xb19b86
                    x,y,z=sculpt(x,y,z)
                elif name=='body' and y>5.78:
                    lum=.88+.17*(z>1.06)+.05*math.sin(y*16+x*5)
                    if 7.14<y<7.43 and z>1.22:lum*=.83
                    if look==2 and y<6.67 and z>.51:lum*=.81
                    color=shade(skin,lum)
                    if 6.578<y<6.714 and a<.26 and z>1.32:color=[0x743f34,0x914942,0x5e3026][look]
                    if y>7.91 or (z<0 and y>6.95):color=hair
                    x,y,z=sculpt(x,y,z)
                cache[i]=vertex(x,y,z,color)
            indices.append(cache[i])
        face(*indices)
# Tapered strand and piping sweeps with transported cross sections.
def cord(path,r,c,group=0,taper=False,segments=5):
    path=np.asarray(path,dtype=float)
    start=len(pts);up=np.array([0.,0.,1.])
    for j,q in enumerate(path):
        d=path[min(j+1,len(path)-1)]-path[max(0,j-1)]
        d/=max(np.linalg.norm(d),.00001)
        if abs(np.dot(d,up))>.98:up=np.array([1.,0.,0.])
        h=np.cross(d,up);h/=max(.00001,np.linalg.norm(h));up=np.cross(h,d)
        width=r*((.08 if j==0 else 1)*(.045+.955*math.sin(math.pi*(j+.08)/len(path))**.45) if taper else 1)
        for k in range(segments):
            t=k*math.tau/segments
            vertex(*(q+width*(h*math.sin(t)+up*math.cos(t))),shade(c,1+.11*math.sin(t)),group)
            if j:
                a=start+j*segments+k;b=a+1 if k<segments-1 else a-segments+1
                face(a-segments,b-segments,b,a)
def scalp(t,u):
    limit=1.98-.96*math.cos(t)+.08*math.sin(5*t+look)
    h=u*limit
    return np.array([.849*math.sin(h)*math.sin(t),7.46+1.145*math.cos(h),.54+1.083*math.sin(h)*math.cos(t)])
for j in range(16):
    for k in range(65):
        t=k*math.tau/64;q=scalp(t,j/15)
        n=vertex(*q,shade(hair,.85+.17*math.sin(t*18)),9)
        if j*k:face(n-66,n-65,n,n-1)
for j in range(82):
    t=j*math.tau/82
    path=[]
    for k in range(10):
        u=k/9
        q=scalp(t+(.32 if look!=2 else -.19)*u,1-u*.96)
        q[1]+=.035+.072*math.sin(u*math.pi)
        if look==0:q+=np.array([.073*math.sin(t*4+u*17),.046*math.sin(u*19+j),.055*math.cos(t+u*19)])
        if look==1:q[0]-=.18*u
        if look==2:q[2]-=.25*u
        path.append(q)
    tone=0x57514c if look==2 and (j*7)%17<4 else shade(hair,.8+(j%7)*.08)
    cord(path,[.08,.048,.051][look],tone,9,True)
if look==1:
    for i in range(3):
        cord([(.2*math.sin(k*.82+i*2.094),7.8-k*.085,-.45-.046*k+.09*math.cos(k*.82+i*2.094)) for k in range(45)],.15,hair,9,True,7)
if look==2:
    for j in range(11):
        cord([(.36*math.cos(a),8.33+.36*math.sin(a),-.05-j*.043) for a in np.linspace(0,math.tau,20)],.12,shade(hair,1+.17*(j%3)),9)
for side in [-1,1]:
    brow=[]
    for j in range(10):
        u=j/9
        brow.append(sculpt(side*(.115+u*.415),7.448+.074*math.sin(u*2.9)-u*.032,1.478-.174*u*u))
    cord(brow,[.035,.025,.036][look],hair,9,True)
# Folded gaiters with leather ties. Model in the lower-leg frame.
for side in [-1,1]:
    for j in range(15):
        for k in range(25):
            u=j/14;t=math.tau*k/24
            y=-5.91+1.28*u+.06*math.sin(t)
            radius=.57+.146*u+.047*math.cos(j*1.7)
            dye=[0x513726,0x423127,0x3e2925][look]
            if j in (2,10,13):dye=[0xb37b43,0x986c43,0xbb9458][look]
            n=vertex(side*(1.99-.1*u)+radius*math.sin(t),y,-.036+radius*1.06*math.cos(t),dye,5+int(side>0))
            if j*k:face(n-26,n-25,n,n-1)
# Overlapping split linen panels, folded sash and a sloped working shoulder mantle.
for j in range(24):
    vj=j/23
    for k in range(65):
        t=k*math.tau/64
        y=1.47-vj*[3.06,2.24,3.62][look]+vj*(.11*math.sin(t*5)+.22*math.cos(t+look))
        r=1.98+vj*[.48,.47,.63][look]+.066*vj*math.sin(16*t+vj)
        if look==1:y+=vj*.72*math.sin(t+.4)
        if look==0:y+=vj*.64*max(0,math.cos(t))**9
        col=lining if j in (20,22) else shade(cloth,.89+.09*math.sin(t*16))
        if j in (17,18,19) and k%4==abs(18-j):col=shade(lining,.87)
        n=vertex(r*math.sin(t),y,.21+(1.49+.24*vj)*math.cos(t),col)
        if j*k:face(n-66,n-65,n,n-1)
for j in range(10):
    for k in range(65):
        t=k*math.tau/64
        n=vertex((2.19-j*.017)*math.sin(t),.83+j*.074+.16*math.sin(t),.2+(1.68-.008*j)*math.cos(t),
                 lining if j in (1,8) else [0x79462b,0x744536,0x322f2d][look],0)
        if j*k:face(n-66,n-65,n,n-1)
for j in range(16):
    u=j/15
    for k in range(65):
        t=k*math.tau/64;r=.78+u*[1.34,.99,1.38][look]
        y=6.21-u*(1.25+[.25,.16,.63][look]*(1-math.sin(t)))+.12*math.cos(t*2)
        if look==1:y+=u*.52
        if look==0:y-=u*.48*math.sin(t)
        n=vertex(r*math.sin(t),y,.32+(.86+.56*u)*math.cos(t),lining if j in (2,14) else [0x843d29,0x293c39,0x554235][look],0)
        if j*k:face(n-66,n-65,n,n-1)
# Leather strap traverses the front and back, with two narrow contrast stitches.
for back in [-1,1]:
    for j in range(30):
        u=j/29
        for k in range(9):
            a=k/8;x=(1 if look==1 else -1)*(-1.36+2.66*u+.39*(a-.5))
            n=vertex(x,5.42-4.23*u,.32+back*(1.65-.21*abs(x)+.045*math.sin(a*3.14)),
                     0xc28b58 if k in (1,7) else 0x503126,0)
            if j*k:face(n-10,n-9,n,n-1)
if look==2:
    for j in range(18):
        for k in range(49):
            t=k*math.tau/48
            n=vertex((1.85+j*.018)*math.sin(t),1.42+j*.169,.3+(1.39+j*.004)*math.cos(t),0x292d32 if (j%3==0 or k%4==0) else 0x4c5053,0)
            if j*k:face(n-50,n-49,n,n-1)
# Buttoned linen opening, leather utility pouch, hand-bound hems.
for j in range(5):
    x=.1;y=1.83+j*.45
    if look==2:break
    cord([(x,y,1.6),(x,y,1.73)],.055,lining,0,False,8)
for j in range(13):
    for k in range(25):
        a=k*math.tau/24
        x=(1 if look==1 else -1)*(1.44+.51*math.sin(a))
        y=.24+j*.097
        z=1.39+.34*math.cos(a)
        n=vertex(x,y,z,0xbd8d5e if j in (2,9) else 0x593323,0)
        if j*k:face(n-26,n-25,n,n-1)
for i in range(3):
    cord([((1 if look==1 else -1)*1.44,.75+.15*i,1.68),((1 if look==1 else -1)*1.44,.75+.15*i,1.78)],.062,lining)
with open('Assets/Resources/'+['Guard','Ranger','Court'][look]+'.bytes','wb') as f:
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
with open('Assets/Resources/'+['Scout','Runner','Elder'][look]+'.bytes','wb') as f:
    f.write(struct.pack('<ii',len(small),len(reduced)))
    for p in small:f.write(struct.pack('<fffIBBf',*p))
    for tri in sorted(reduced):f.write(struct.pack('<HHH',*tri))
print(len(small),len(reduced))
