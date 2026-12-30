"""Compare the last five complete telemetry windows ending near the swipe.
These per-window means cannot identify an individual presented frame.
"""
import re,sys,statistics
from pathlib import Path
import numpy as np
from PIL import Image
for folder in sys.argv[1:]:
    d=Path(folder)
    print(d)
    for build in ('control','Dhara'):
        lines=(d/(build+'-route.txt')).read_text().split('PAGE 2')[-1].splitlines()
        rows=[dict((k,int(v)) for k,v in re.findall(r'(\w+)=(\d+)',line))
              for line in lines if 'COST frames=' in line][-5:]
        assert len(rows)==5
        print(build,'frames',sum(r['frames'] for r in rows))
        for k in ('glCpuUs','sceneryUs','terrainSubsetUs','objectsUs','uploadUs','rigUsTotal','hudUsTotal','draws','tris'):
            a=[r[k]/(r['frames'] if k.endswith('Total') else 1) for r in rows]
            print(k,'window median/max',round(statistics.median(a)),round(max(a)))
    for ref,variants in [('dryLand',['wetLand']),('skyWater',['mirror','glow','mist','grade','combined'])]:
        def rgb(k):
            return np.asarray(Image.open(d/(k+'.png')).convert('RGB'),float)
        for k in variants:
            delta=np.abs(rgb(k)-rgb(ref))
            print(ref,k,delta.shape[:2],'RGB MAE',round(delta.mean(),3))
