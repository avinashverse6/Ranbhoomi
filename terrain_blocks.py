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
