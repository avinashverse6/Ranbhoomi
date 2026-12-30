"""Project the baked virtual props through an unobstructed settled 960x540 camera.
This guard checks vertices at clip keys, not blended frames or visibility after depth."""
import numpy as np
import struct
from pathlib import Path
for model in ('travel','courier'):
    data=Path('out/mobile',model+'.mesh').read_bytes()
    bones,n,parts=struct.unpack_from('<3I',data)
    i=12;clips={};items={}
    for _ in range(n):
        k=struct.unpack_from('<I',data,i)[0];i+=4
        key=data[i:i+k].decode();i+=k
        frames=struct.unpack_from('<I',data,i)[0];i+=4
        clips[key]=np.frombuffer(data,'<f',frames*bones*12,i).reshape(frames,bones,3,4)
        i+=frames*bones*48
    for _ in range(parts):
        kind,flag,count,t,k=struct.unpack_from('<5I',data,i);i+=44+k
        if flag:items.setdefault(flag,[]).append(np.frombuffer(data,'<f',count*20,i).reshape(count,20))
        i+=count*80+t*4
    for flag,names in enumerate([['CrescentArc','AltCrescentArc'],['ReedReach','Cast'],['BellRise','AltBellRise'],['BowDraw','AltBowDraw','ArcHold']],1):
        v=np.concatenate(items[flag])
        for name in names:
            clip=clips[name]
            xyz=((clip[:,v[:,12:16].astype(int)]*np.c_[v[:,:3],np.ones(len(v))][None,:,None,None,:]).sum(4)*v[None,:,16:20,None]).sum(2)
            for aim in (0,1):
                pitch=.264;room=1 if flag in (2,4) else .8
                focus=aim*int(flag==4)
                tan=np.tan(np.radians((53-17*aim+8*focus+aim*(12 if flag==2 else 8 if flag==3 else 0))/2))
                dist=1.58+.48*room-.17*aim+(.19+.19*aim if flag==2 else 0)
                offset=min(.4+(.12+.195*room)*(1-aim),dist*tan*(.68+.075*room))
                y=xyz[:,:,1]-1.4-.025*(1-aim)-.11*focus
                z=xyz[:,:,2]
                depth=dist+z*np.cos(pitch)-y*np.sin(pitch)
                x=480-270*(xyz[:,:,0]+offset)/(depth*tan)
                h=270-270*(y*np.cos(pitch)+z*np.sin(pitch))/(depth*tan)
                outside=((depth<.09)|(x<0)|(x>960)|(h<0)|(h>540)).any(1)
                overlap=((h<105)&(h>=12)&(x>=517.56)&(x<=771)).any(1)
                print(model,name,aim,len(clip),'top',round(h.min()),'edge',outside.sum(),'panel',overlap.sum())
                assert not outside.any() and not overlap.any(),(model,name,aim)
