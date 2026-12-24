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
