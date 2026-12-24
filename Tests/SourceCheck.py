import json,pathlib,re
P=pathlib.Path
assets=P('Assets')
seen=set()
for path in assets.rglob('*'):
    if path.suffix=='.meta': continue
    meta=P(str(path)+'.meta').read_text()
    guid=re.search(r'guid: ([0-9a-f]{32})',meta)[1]
    assert guid not in seen
    seen.add(guid)
scene=P('Assets/Scenes/Courtyard.unity')
settings=P('ProjectSettings/EditorBuildSettings.asset').read_text()
assert str(scene) in settings
for asset,text in [(scene,settings),(P('Assets/Scripts/Courtyard.cs'),scene.read_text())]:
    guid=P(str(asset)+'.meta').read_text().splitlines()[1]
    assert guid in text
assert 'class Courtyard : MonoBehaviour' in P('Assets/Scripts/Courtyard.cs').read_text()
assert P('Assets/Resources/Sandstone.shader').exists()
config=P('ProjectSettings/ProjectSettings.asset').read_text()
for line in ['AndroidTargetArchitectures: 1','AndroidMinSdkVersion: 25','AndroidTargetSdkVersion: 35','m_APIs: 0b000000','activeInputHandler: 0','ForceInternetPermission: 0']:
    assert line in config
assert all(k.startswith('com.unity.modules.') for k in json.loads(P('Packages/manifest.json').read_text())['dependencies'])
assert all(not re.search('UnityWebRequest|HttpClient|AnalyticsService|Unity.Services|System.Net',p.read_text()) for p in P('Assets/Scripts').glob('*.cs'))
print('PASS scene references, unique asset IDs, Android settings and package checks')
import hashlib,struct
credits=P('ASSET_LICENSES.md').read_text()
for jpg in assets.glob('Resources/*.jpg'):
    assert hashlib.sha256(jpg.read_bytes()).hexdigest() in credits
for name in ['Guard','Scout','Ranger','Court','Runner','Elder']:
    data=P(f'Assets/Resources/{name}.bytes').read_bytes()
    n,t=struct.unpack_from('<ii',data)
    assert 0<n<65535 and len(data)==8+22*n+6*t
    for x,y,z,c,a,b,w in struct.iter_unpack('<fffIBBf',data[8:8+22*n]):
        assert -1<x<1 and -0.1<y<2.2 and -1<z<1 and a<11 and b<11 and 0<=w<=1
    assert max(i[0] for i in struct.iter_unpack('<H',data[8+22*n:]))<n
    print(name,n,'vertices',t,'triangles')
guard=P('Assets/Editor/AndroidGuard.cs').read_text()
assert all(s in guard for s in ('lib/armeabi-v7a/libil2cpp.so','android.permission.INTERNET','BuildFailedException','android.permission.ACCESS_NETWORK_STATE'))
print('PASS CC0 photo digests, joint weights, triangle bounds, guard presence')
data=P('Assets/Resources/Grove.bytes').read_bytes()
cursor=0
for expected in [716,820,504,784]:
    n=struct.unpack_from('<i',data,cursor)[0]
    assert n==3*expected
    cursor+=4+20*n
assert cursor==len(data)
textures=re.findall(r'Resources.Load<Texture2D>\("([^"]+)"\)',P('Assets/Scripts/Courtyard.cs').read_text())
assert len(textures)==22
for asset in textures:assert any(P("Assets/Resources").glob(asset+".*"))
print('PASS vegetation data, 22 material maps')
import math
names=re.findall(r'"([a-z0-9_]+)"',P('Assets/Scripts/Market.cs').read_text().split('Names={')[1].split('}')[0])
assert len(names)==10
market=P('Assets/Resources/Market.bytes').read_bytes()
assert hashlib.sha256(market).hexdigest() in credits
cursor=total=0
for name in names:
    assert P('Assets/Resources/'+name+'.jpg').exists()
    n=struct.unpack_from('<i',market,cursor)[0]
    assert 0<n<65535 and n%3==0
    total+=n//3
    cursor+=4
    assert all(math.isfinite(x) for (x,) in struct.iter_unpack('<f',market[cursor:cursor+n*20]))
    cursor+=20*n
assert cursor==len(market)
for shader in ('Horizon','Monsoon','Sandstone','Orchard','Bazaar'):
    code=P('Assets/Resources/'+shader+'.shader').read_text()
    assert code.count('{')==code.count('}') and 'ENDCG' in code
for hdr in assets.glob('Resources/*.hdr'):assert hashlib.sha256(hdr.read_bytes()).hexdigest() in credits
print('PASS 10 prop meshes,',total,'triangles, HDR digest and shader file structure')
textures+=names
resources=P('Assets/Resources')
cost=0
assert len(set(textures))==32
for name in textures:
    path,=[p for p in resources.glob(name+'.*') if p.suffix in ('.hdr','.jpg','.png')]
    meta=P(str(path)+'.meta').read_text()
    assert 'textureFormat: '+('4' if path.suffix=='.png' else '3') in meta
    assert 'streamingMipmaps: 0' in meta and 'textureCompression: 0' in meta
    cost+=int(re.search('maxTextureSize: ([0-9]+)',meta)[1])**2*4*4/3
print('32 explicit Android images, mipmapped RGBA upper estimate %.2f MiB'%(cost/1048576))
for name in ('Sandstone','Monsoon','Orchard'):
    shader=(resources/(name+'.shader')).read_text()
    slots=set(re.search(r'sampler2D (.*?);',shader)[1].split(','))
    material={'Monsoon':'landscape','Sandstone':'mat','Orchard':'leaves'}[name]
    assert 0<len(slots)<=8
    assert set(re.findall(material+r'\.SetTexture\("(_\w+)"',P('Assets/Scripts/Courtyard.cs').read_text()))==slots
print('PASS sampler budgets and material bindings')
