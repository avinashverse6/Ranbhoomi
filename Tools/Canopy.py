"""Build mobile geometry from the verified Poly Haven glTF 1K bundles."""
import json,sys,struct,os
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
root=sys.argv[1]
def read(name,mesh,prim):
    path=os.path.join(root,name)
    j=json.load(open(path+'.gltf'))
    def column(index):
        a=j['accessors'][index];v=j['bufferViews'][a['bufferView']]
        assert 'byteStride' not in v
        dt={5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']]
        n=a['count']
        return np.fromfile(path+'.bin',dt,n*dict(VEC3=3,VEC2=2,SCALAR=1)[a['type']],offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(n,-1)
    p=j['meshes'][mesh]['primitives'][prim]
    return column(p['attributes']['POSITION']),column(p['attributes']['TEXCOORD_0']),column(p['indices']).reshape(-1,3)
def cluster(x,t,f,size):
    _,keep,indices=np.unique(np.round(x/size).astype(int),axis=0,return_index=True,return_inverse=True)
    triangles=indices.flatten()[f]
    unique=np.diff(np.sort(triangles),axis=1).min(axis=1)>0
    return x[keep],t[keep],triangles[unique]
def foliage(x,t,f):
    ed=coo_matrix((np.ones(f.size),(f.ravel(),f[:,[1,2,0]].ravel())),shape=(len(x),len(x)))
    n,groups=connected_components(ed,directed=False)
    ids=groups[f[:,0]]
    print(n,np.unique(np.bincount(ids),return_counts=True)[0][:20])
    samples=np.random.default_rng(20).choice(n,min(410,n),replace=False)
    result=[]
    for k in samples:
        tri=f[ids==k]
        if len(tri)<1: continue
        pos=x[tri];c=pos.mean((0,1))
        uv=t[tri].reshape(-1,2);low=uv.min(0);high=uv.max(0)
        corners=np.array([low,[high[0],low[1]],high,[low[0],high[1]]])[[0,1,2,0,2,3]]
        axes=np.linalg.lstsq(uv-uv.mean(0),pos.reshape(-1,3)-c,rcond=None)[0]
        pos=c+(corners-uv.mean(0))@axes*13
        result.append(np.column_stack((pos,corners)).reshape(2,3,5))
    return np.concatenate(result)
def flat(v,t,f):return np.concatenate([v[f],t[f]],axis=2)
if __name__=='__main__':
    a=flat(*cluster(*read('island_tree_01',0,0),.21))
    b=foliage(*read('island_tree_01',0,1))
    c=flat(*cluster(*read('namaqualand_boulder_03',0,0),.32))
    d=flat(*read('fern_02',2,0))
    for k in [a,b,c,d]:print(k.shape,k[:,:,:3].min((0,1)),k[:,:,:3].max((0,1)))
    with open('Assets/Resources/Grove.bytes','wb') as out:
        for k in [a,b,c,d]:
            out.write(struct.pack('<i',len(k)*3))
            k.astype('<f4').tofile(out)
