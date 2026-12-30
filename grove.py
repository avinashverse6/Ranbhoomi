"""Regional canopy variants and orthographic LOD bakes from the shipped CC0 source."""
import io
import numpy as np
from PIL import Image

species=(10,17,18)
names=('Mango','Banyan','Neem')
def sculpt(v,k):
    x,y,z=v[:,:3].T.astype(float)
    t=np.arctan2(z,x)
    d=np.hypot(x,z)
    w=np.clip((y-.36)/1.8,0,1)
    if k==10: # dense rounded outer mantle, drooping terminal sprays
        r=1+w*(.075*np.sin(5*t+.8*y)+.07-.08*(y-2.65)**2)
        h=y-w*(.115*d*d-.09*np.cos(4*t))
    elif k==17: # broad, shelf-like spreading crown
        r=1+w*(.32+.08*np.cos(4*t+.48*y))
        h=y-w*(.34*(y-2.35)+.065*d*d-.08*np.cos(3*t))
    else: # high, open and asymmetric lobes
        r=1+w*(-.19+.14*np.sin(3*t+1.1*y))
        h=y*1.16+w*(.19*np.sin(3*t+.6*y)+.11*d)
    return np.column_stack((r*x+(.082*y if k==18 else 0),h,r*z))

def roots(wood):
    # Join actual branch vertices. Suspended ends stay above passage height
    # outside the stem footprint. No new collision surfaces.
    rng=np.random.default_rng(1704)
    strands=[]
    for j in range(13):
        t=j*2.4
        p=wood[np.argmin(np.linalg.norm(wood-[1.12*np.cos(t),2.25,1.12*np.sin(t)],axis=1))]
        h=np.hypot(p[0],p[2])
        q=p.copy()
        if j%3==0:
            q[[0,2]]*=.19/max(h,.01);q[1]=-.03
        else:
            q[1]=min(p[1]-.1,rng.uniform(1.42,1.81))
        for l in range(2):
            for a in range(4):
                for f,b in ((0,0),(1,0),(1,1),(0,0),(1,1),(0,1)):
                    v=(l+f)/2;u=(a+b)/4
                    r=.026+.018*v if j%3==0 else .022-.017*v
                    pos=(1-v)*p+v*q+[r*np.cos(u*6.283)+.028*np.sin(v*3.14),0,r*np.sin(u*6.283)]
                    strands.append([*pos,u,v])
    return np.asarray(strands)

def twigs(wood,card):
    # Tapered side branches support outlying clusters. Join the nearest
    # existing branch and share the trunk batch, with no additional material.
    tips=card[:,[0,1,3],:].mean(1)*.25+card.mean(1)*.75
    trunk=np.unique(wood.round(3),axis=0)
    dist=((tips[:,None]-trunk[None])**2).sum(2)
    order=np.argsort(dist.min(1))[::-1]
    chosen=[];vertices=[]
    for i in order:
        q=tips[i]
        if dist[i].min()<.21 or len(chosen)>=56:break
        if any(np.linalg.norm(q-t)<.40 for t in chosen):continue
        chosen.append(q)
        p=trunk[dist[i].argmin()]
        axis=q-p;axis/=np.linalg.norm(axis)
        side=np.cross(axis,[0,0,1] if abs(axis[2])<.9 else [1,0,0])
        side/=np.linalg.norm(side)
        for r in (side,np.cross(side,axis)):
            for t,w in ((0,-1),(1,-1),(1,1),(0,-1),(1,1),(0,1)):
                vertices.append([*((q if t else p)+r*w*(.013 if t else .038)),.5+.1*w,t*.9])
    return np.asarray(vertices).reshape(-1,5)

def bake(parts):
    # Depth-tested, alpha-cut UV rasterization. Transparent gutters isolate mip levels.
    size=512
    cloud=np.concatenate([a for a,_,_,_ in parts])
    half=max(abs(cloud[:,0]))*1.045
    top=cloud[:,1].max()*1.025
    rgba=np.zeros((size,size,4),np.uint8)
    depth=np.full((size,size),-np.inf)
    for points,uv,shade,bitmap in parts:
        pixels=np.asarray(bitmap.convert('RGBA'))
        for tri,st,rgb in zip(points.reshape(-1,3,3),uv.reshape(-1,3,2),shade.reshape(-1,3,3)):
            x=(.5+.5*tri[:,0]/half)*(size-1)
            y=(1-tri[:,1]/top)*(size-1)
            det=(x[1]-x[0])*(y[2]-y[0])-(y[1]-y[0])*(x[2]-x[0])
            if abs(det)<.01:continue
            j,i=np.mgrid[max(0,int(y.min())):min(size,int(y.max())+1),max(0,int(x.min())):min(size,int(x.max())+1)]
            u=((i-x[0])*(y[2]-y[0])-(j-y[0])*(x[2]-x[0]))/det
            v=((j-y[0])*(x[1]-x[0])-(i-x[0])*(y[1]-y[0]))/det
            mask=(u>=0)&(v>=0)&(u+v<=1)
            if not mask.any():continue
            j,i=j[mask],i[mask];weights=np.column_stack(((1-u-v)[mask],u[mask],v[mask]))
            a,b=(weights@st%1).T
            sample=pixels[(b*len(pixels)).astype(int),(a*pixels.shape[1]).astype(int)]
            z=weights@tri[:,2]
            show=(sample[:,3]>=96)&(z>depth[j,i])
            sample[:,:3]=np.clip(sample[:,:3]*(weights@rgb)/225,0,255)
            rgba[j[show],i[show]]=sample[show];depth[j[show],i[show]]=z[show]
    assert (rgba[:,:,3]>96).sum()>25000
    return Image.fromarray(rgba),half,top

def create(Model,textures,trunk,crown,leaf,bark):
    atlas=Image.new('RGBA',(512,1536))
    bounds={}
    for row,k in enumerate(species):
        m=Model()
        wood=sculpt(trunk,k)
        stems=np.column_stack((wood,trunk[:,3:]))
        if k==17:stems=np.vstack((stems,roots(wood)))
        leaves=sculpt(crown,k)
        # Bring the occasional detached upper spray back to the branch mass.
        cards=leaves.reshape(-1,6,3)
        centres=cards.mean(1)
        high=np.maximum(0,centres[:,1]-[3.65,3.05,4.68][row])
        cards[:,:,1]-=.66*high[:,None]
        stems=np.vstack((stems,twigs(wood,cards)))
        c=np.broadcast_to(([202,183,155],[177,167,153],[198,181,161])[row],(len(stems),3))
        m.mesh(stems[:,:3],c,None,stems[:,3:],'wood_table_001.jpg')
        shade=np.clip(.57+.43*leaves[:,1]/leaves[:,1].max()-.045*leaves[:,0],.45,1)
        rgb=shade[:,None]*([190,215,158],[177,208,162],[218,234,161])[row]
        n=leaves.copy();n[:,1]-=leaves[:,1].mean()
        n/=np.maximum(.001,np.linalg.norm(n,axis=1,keepdims=True));n[:,1]+=1.16
        m.mesh(leaves,rgb,None,crown[:,3:],'Broadleaf.png',n,True)
        m.save('prop'+str(k))
        img,w,h=bake([(stems[:,:3],stems[:,3:],c,bark),(leaves,crown[:,3:],rgb,leaf)])
        atlas.paste(img,(0,row*512));bounds[k]=(w,h,row)
        print(names[row],(len(stems)+len(leaves))//3,'triangles',round(w,2),round(h,2))
    buf=io.BytesIO();atlas.save(buf,'PNG');textures['Canopy.png']=buf.getvalue()
    return bounds,atlas

def sprays(leaf,crown):
    # The source maps an individual leaf to each broad quad. Replace it with
    # an authored branchlet of small photographed leaves, no extra triangles.
    from PIL import ImageDraw,ImageEnhance
    rng=np.random.default_rng(8202)
    patches=crown.reshape(-1,6,5)
    uv=patches[:,:,3:]
    boxes=np.unique(np.column_stack((uv.min(1),uv.max(1))).round(4),axis=0)
    sources=[leaf.crop(tuple(np.rint(q*[*leaf.size,*leaf.size]).astype(int))) for q in boxes]
    result=Image.new('RGBA',(1024,1024))
    for i in range(8):
        patch=Image.new('RGBA',(256,512))
        bend=rng.uniform(-27,27)
        def stem(t):return 126+bend*np.sin(5*t),474-414*t
        ImageDraw.Draw(patch).line([stem(t/40) for t in range(41)],fill=(110,91,45,255),width=4)
        for j in range(15):
            t=(j+.45)/16
            x,y=stem(t)
            side=1 if j%2 else -1
            a=side*rng.uniform(35,71)*(1-.65*t**4)
            length=rng.integers(93,145)
            layer=sources[rng.integers(len(sources))].resize((rng.integers(44,70),length))
            layer=ImageEnhance.Brightness(layer).enhance(.78+.28*t+rng.uniform(-.12,.12))
            layer=layer.rotate(a,expand=True,resample=Image.Resampling.BICUBIC)
            patch.alpha_composite(layer,(round(x-.36*length*np.sin(np.radians(a))-layer.width/2),
                                         round(y-.36*length*np.cos(np.radians(a))-layer.height/2)))
        alpha=np.array(patch.getchannel('A'),float)
        j,i2=np.indices(alpha.shape)
        border=np.minimum.reduce([j,i2,511-j,255-i2])
        patch.putalpha(Image.fromarray((alpha*np.clip((border-3)/7,0,1)).astype('B')))
        result.paste(patch,(256*(i%4),512*(i//4)))
    q=(uv-uv.min(1)[:,None,:])/np.ptp(uv,axis=1)[:,None,:]
    slots=rng.integers(8,size=len(q))
    uv[:]=(q+np.column_stack((slots%4,slots//4))[:,None,:])/[4,2]
    return result
