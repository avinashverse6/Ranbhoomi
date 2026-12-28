from pathlib import Path
import zipfile,subprocess
p=Path('out/Dhara.apk')
info=subprocess.check_output(['aapt','dump','badging',str(p)],text=True)
assert "sdkVersion:'26'" in info and "launchable-activity: name='game.dhara.Main'" in info
assert 'uses-permission' not in info
with zipfile.ZipFile(p) as z:
 assert Path('cast/Rocketbox.txt').read_bytes() in z.read('assets/Notices.txt')
 assert 'classes.dex' in z.namelist() and not any(n.startswith('lib/') for n in z.namelist())
 for f in Path('out/mobile').iterdir():assert z.read('assets/'+f.name)==f.read_bytes()
 print('Universal DEX, GLES3, APK bytes',p.stat().st_size)
