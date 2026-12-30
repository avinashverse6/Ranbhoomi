"""Project the baked virtual props through an unobstructed settled 960x540 camera.
Default check covers keys. --sweep adds midpoint skin matrices and pitch/zoom extrema.
No depth test, camera obstruction, yaw lag or cross-clip blending."""
import numpy as np
import struct,sys
experiment="--pitch-room" in sys.argv
sweep=experiment or "--sweep" in sys.argv
from collections import defaultdict
totals=defaultdict(lambda:np.zeros(3,dtype=int))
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
    for flag,names in list(enumerate([['CrescentArc','AltCrescentArc'],['ReedReach','Cast'],['BellRise','AltBellRise'],['BowDraw','AltBowDraw','ArcHold']],1))+[(10,['Halo','Orbit']),(11,['Crest','Eclipse'])]:
        v=np.concatenate(items[flag])
        for name in names:
            clip=clips[name]
            xyz=((clip[:,v[:,12:16].astype(int)]*np.c_[v[:,:3],np.ones(len(v))][None,:,None,None,:]).sum(4)*v[None,:,16:20,None]).sum(2)
            if sweep:
                # Linear skin matrix interpolation commutes with weighted projection to world.
                xyz=np.concatenate([xyz,(xyz[:-1]+xyz[1:])*.5])
            for pitch in ((-.24,-.14,-.04,.264,.46,.56,.66,.76,.86) if sweep else (.264,)):
              for aim in ((0,.5,1) if sweep else (0,1)):
                room=1 if flag in (2,4) else .8
                focus=aim*int(flag==4)
                tan=np.tan(np.radians((53-17*aim+8*focus+aim*(12 if flag in (2,11) else 8 if flag==3 else 0))/2))
                dist=1.58+.48*room-.17*aim+(.19+.25*aim if flag in (2,11) else 0)
                if experiment:dist+=.8*max(0,(.264-pitch)/.504,(pitch-.264)/.596)
                offset=min(.4+(.12+.195*room)*(1-aim),dist*tan*(.68+.075*room))
                if flag==4:offset+=.17+.04*aim
                y=xyz[:,:,1]-1.4-.025*(1-aim)-.11*focus
                if experiment:y-=.50*max(0,(pitch-.264)/.596)
                z=xyz[:,:,2]
                depth=dist+z*np.cos(pitch)-y*np.sin(pitch)
                x=480-270*(xyz[:,:,0]+offset)/(depth*tan)
                h=270-270*(y*np.cos(pitch)+z*np.sin(pitch))/(depth*tan)
                outside=((depth<.09)|(x<0)|(x>960)|(h<0)|(h>540)).any(1)
                overlap=((h<105)&(h>=12)&(x>=517.56)&(x<=771)).any(1)
                totals[pitch,name]+=len(x),outside.sum(),overlap.sum()
                if sweep:continue
                print(model,name,aim,len(clip),'top',round(h.min()),'edge',outside.sum(),'panel',overlap.sum())
                assert not outside.any() and not overlap.any(),(model,name,aim)

if sweep:
    for k,v in sorted(totals.items()): print(k,*v)
    print("samples, edge, panel",*sum(totals.values()))
