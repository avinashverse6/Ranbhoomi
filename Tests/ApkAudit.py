"""Read a local APK as a ZIP without installing it or extracting code."""
import sys,zipfile,pathlib
p=pathlib.Path(sys.argv[1])
print('APK bytes',p.stat().st_size)
with zipfile.ZipFile(p) as apk:
    assert apk.testzip() is None
    groups={}
    for entry in apk.infolist():
        key='Unity data' if entry.filename.startswith('assets/bin/Data/') else entry.filename.split('/')[0]
        packed,raw=groups.get(key,(0,0))
        groups[key]=packed+entry.compress_size,raw+entry.file_size
        if 'resources.assets' in entry.filename or 'data.unity3d' in entry.filename:
            print(entry.filename,entry.compress_size,entry.file_size)
    for key,(packed,raw) in sorted(groups.items()):
        print(key,'compressed',packed,'uncompressed',raw)
    assert 'lib/armeabi-v7a/libil2cpp.so' in apk.namelist()
    print('Unity archives may contain additional compression. Use BuildReport for per-object confirmation.')
