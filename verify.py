import hashlib,pathlib,struct,zipfile,subprocess,sys,os
root=pathlib.Path('out')
for abi,machine in [('armeabi-v7a',40),('arm64-v8a',183),('x86_64',62)]:
 p=root/(abi+'.apk');size=p.stat().st_size
 assert size<1000000000
 with zipfile.ZipFile(p) as z:
  assert not z.testzip()
  libs=[k for k in z.namelist() if k.startswith('lib/')]
  assert sorted(libs)==sorted(['lib/'+abi+'/lib'+k+'-jni.so' for k in ['filament','gltfio']])
  for lib in libs:
   b=z.read(lib)
   assert b[:4]==b'\x7fELF' and struct.unpack_from('<H',b,18)[0]==machine
  for item in pathlib.Path('assets').iterdir():
   assert item.read_bytes()==z.read(str(item))
 info=subprocess.check_output(['aapt','dump','badging',str(p)],text=True)
 assert "sdkVersion:'26'" in info and "launchable-activity: name='game.dhara.Main'" in info
 assert 'uses-permission:' not in info
 h=hashlib.sha256(p.read_bytes()).hexdigest()
 p.with_suffix('.sha256').write_text(h+'  '+p.name+'\n')
 print('VERIFIED',abi,size,h)
