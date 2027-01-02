from pathlib import Path
import zipfile,subprocess
p=Path('out/Dhara.apk')
info=subprocess.check_output(['aapt','dump','badging',str(p)],text=True)
assert "sdkVersion:'26'" in info and "launchable-activity: name='game.dhara.Main'" in info
assert "application-label:'Ranbhoomi'" in info and "package: name='game.dhara'" in info
with zipfile.ZipFile(p) as icons:
 names=icons.namelist()
 assert any(n.endswith('/ranbhoomi.xml') for n in names)
 assert sum(n.endswith('/ranbhoomi.png') for n in names)==5
 assert sum(n.endswith('/crest.png') for n in names)==5
assert 'uses-permission' not in info
with zipfile.ZipFile(p) as z:
 assert Path('cast/Rocketbox.txt').read_bytes() in z.read('assets/Notices.txt')
 assert 'classes.dex' in z.namelist() and {n for n in z.namelist() if n.startswith('lib/')}=={'lib/'+abi+'/libtiming.so' for abi in ('armeabi-v7a','arm64-v8a','x86_64')}
 for f in Path('out/mobile').iterdir():assert z.read('assets/'+f.name)==f.read_bytes()
 print('Universal DEX, GLES3, APK bytes',p.stat().st_size)
