"""Bake ETC2 RGBA8/EAC sidecars from exactly the original RGBA mip chain."""
from pathlib import Path
import struct
import numpy as np
import etcpak

def bake(path):
    with path.open('rb') as inp, path.with_suffix('.etc').open('wb') as out:
        header=inp.read(8)
        w,h=struct.unpack('<II',header)
        out.write(header)
        assert w==h and w==1024
        while True:
            source=np.frombuffer(inp.read(w*h*4),np.uint8).reshape(h,w,4)
            padded=np.pad(source,((0,-h%4),(0,-w%4),(0,0)),mode='edge')
            blocks=etcpak.compress_etc2_rgba(padded.tobytes(),padded.shape[1],padded.shape[0])
            assert len(blocks)==padded.size//4
            out.write(blocks)
            if w==h==1:break
            w,h=max(w//2,1),max(h//2,1)
        assert not inp.read(1)
        print(path.name,inp.tell()-8,out.tell()-8)
for name in ('grass_ground','brown_mud_03','grass_path_2','rocky_terrain_02','ganges_river_pebbles'):
    bake(Path('out/mobile')/name)

# Keep the complete, unmodified chain alongside each rival sidecar.
rivals=sorted(Path('out/mobile').glob('rival_*'))
rivals=[path for path in rivals if not path.suffix]
assert len(rivals)==3
for path in rivals:
    bake(path)
    assert path.with_suffix('.etc').stat().st_size==1398136

# Splat weights are independent signals. Store illumination in the EAC alpha
# block and swizzle B to A at texture creation. Preserve linear filtering and
# the original pixel grid. No changes to terrain vertices or collision.
from PIL import Image
def bake_masks(folder):
    seen=set()
    for f in sorted(folder.glob('[0-9]*.mesh')):
        data=f.read_bytes()
        bones,clips,parts=struct.unpack_from('<3I',data)
        assert not bones and not clips
        i=12
        for _ in range(parts):
            kind,flag,n,count,l=struct.unpack_from('<5I',data,i)
            name=data[i+20:i+20+l].decode('ascii')
            i+=44+l+n*32+count*2
            if kind!=2 or name in seen:continue
            seen.add(name)
            with Image.open(folder/name) as im:
                assert im.mode=='RGB' and im.width==im.height and im.width in (256,512)
                r,g,b=im.split()
                pixels=Image.merge('RGBA',(r,g,b,b)).tobytes()
                blocks=etcpak.compress_etc2_rgba(pixels,*im.size)
                assert len(blocks)==im.width*im.height
                (folder/(name+'.weights')).write_bytes(struct.pack('<II',*im.size)+blocks)
        assert i==len(data)
    print('Terrain weight tiles',len(seen))
    assert len(seen)>250
import os
if os.environ.get('WEIGHT_PAIR')=='true':
    bake_masks(Path('out/mobile'))
