from pathlib import Path
import zipfile,subprocess
p=Path('out/Dhara.apk')
info=subprocess.check_output(['aapt','dump','badging',str(p)],text=True)
assert "sdkVersion:'26'" in info and "launchable-activity: name='game.dhara.Main'" in info
assert [line for line in info.splitlines() if line.startswith('uses-permission')] == ["uses-permission: name='android.permission.INTERNET'"]
with zipfile.ZipFile(p) as z:
 assert Path('cast/Rocketbox.txt').read_bytes() in z.read('assets/Notices.txt')
 assert 'classes.dex' in z.namelist() and {n for n in z.namelist() if n.startswith('lib/')}=={'lib/'+abi+'/libtiming.so' for abi in ('armeabi-v7a','arm64-v8a','x86_64')}
 for f in Path('out/mobile').iterdir():assert z.read('assets/'+f.name)==f.read_bytes()
 print('Universal DEX, GLES3, APK bytes',p.stat().st_size)
