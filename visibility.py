"""Replay 0.11 near-list decisions with real placement data, independent of GPU."""
import struct,math
from pathlib import Path
from collections import Counter
trees={10,17,18}
def nearest(x,z):
    return sorted(((x-a)**2+(z-b)**2,i,k,a,b) for i,(k,a,_,b,_,_) in enumerate(data) if abs(a-x)<45 and abs(b-z)<45 and (x-a)**2+(z-b)**2<45**2)
def probe(x,z,split):
    prev=None
    denied=Counter()
    for j in range(41):
        u=x+.82*j;v=z+.82*j
        if prev is None or abs(u-prev[0])+abs(v-prev[1])>3:
            prev=u,v
            items=nearest(u,v)
        prior=16;budget=16;crowns=5;shrubs=3
        for r,i,k,a,b in items:
            dx,dz=a-u,b-v
            q=dx*dx+dz*dz
            if k in [12,13,14,15] or q>=47**2 or (q>=100 and .70710678*(dx+dz)+7<=.39*math.sqrt(q)):continue
            if split and k in trees:
                crowns-=1
                blocked=crowns<0 and r>144
            elif split and k==11:
                shrubs-=1
                blocked=shrubs<0 and r>100
            else:
                budget-=1
                blocked=budget<0 and (not split or r>100)
            prior-=1
            if blocked and prior<0:
                denied['tree' if k in trees else 'prop']+=1
                if q<400:denied['near20']+=1
    return dict(denied)
def corner(warm):
    old=(0,0);switch=0
    for t in range(90):
        x=95+.28*math.sin(t*.45);z=95+.28*math.cos(t*.45)
        if warm and max(old[0]*(x-50),old[1]*(z-50))>18:continue
        now=(1,0) if x>z else (0,1)
        if old!=(0,0) and now!=old:switch+=1
        old=now
    return switch
data=list(struct.iter_unpack('<B5f',Path('assets/placements').read_bytes()))
print('90 samples, strip changes original / hysteresis',corner(False),corner(True))
for tag,x,z in [('Dyers',-350,-186),('Orchard',425,196),('Plain',-136,24),('Pass',371,653),('River',-63,-82)]:
    print(tag,'denied candidate samples',probe(x,z,False),'split',probe(x,z,True))
