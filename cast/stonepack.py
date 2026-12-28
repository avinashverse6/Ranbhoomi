"""Offline source preparation only. Input order is OpenGL normals then ARM."""
from PIL import Image
from pathlib import Path
import sys,hashlib
paths=list(map(Path,sys.argv[1:]))
assert [hashlib.sha256(x.read_bytes()).hexdigest() for x in paths]==[
 '6e8b0e1abac9c6ab0f9a36c04300ea3d0ca83dede3b49485c969a71494ce8d53',
 '6d3327658794a90fc1b52c19dfbb57059b7ea9801f59abd13417e4be7bf40a34']
channels=[c for x in paths for c in Image.open(x).convert('RGB').split()[:2]]
Image.merge('RGBA',[c.resize((512,512),Image.Resampling.LANCZOS) for c in channels]).save(Path(__file__).with_name('wall_nx_ny_ao_r.png'))
