"""Replay a CI preview directory. Depth samples are pre-HUD and not presents."""
import re, statistics, sys
from pathlib import Path
from PIL import Image
import numpy as np

def measure(directory):
    d=Path(directory)
    # Identical frozen Low probe, center-right earth below the facade.
    a,b=[np.asarray(Image.open(d/(name+'.png')).convert('RGB'),float)
         for name in ('redraw','coverTest')]
    assert a.shape==b.shape
    h,w,_=a.shape
    e=abs(a-b)
    crop=e[int(.55*h):int(.78*h),int(.54*w):int(.76*w)]
    print(d,'abs RGB error full, crop mean, crop p95',e.mean(),crop.mean(),np.percentile(crop,95))
    for name in ('Dhara-turn','pin-events'):
        path=d/(name+'.txt')
        if not path.exists():continue
        residents={}
        samples=[]
        costs=[]
        play=False
        published=overflow=crossings=hits=0
        for line in path.read_text().splitlines():
            if 'PAGE 2' in line:play=True
            if play and 'CELL_CHANGE cached=' in line:
                crossings+=1
                hits+=int('cached=true' in line)
            if 'RESIDENT ' in line:
                key,time=line.split()[-2:]
                residents.setdefault(key,[]).append(int(time))
                if play:published+=1
            if 'COVER_DEPTH ' in line:
                key,time,distance,ahead,x,z,passed=line.split()[-7:]
                samples.append((play,key,int(time),float(ahead),int(passed)))
            if 'COVER_OVERFLOW' in line:overflow+=1
            if play and 'COST frames=' in line:
                costs.append(dict((k,int(v)) for k,v in re.findall(r'(\w+)=([0-9]+)',line)))
        print(name,'post-play publications',published,'overflow',overflow)
        for phase in (False,True):
            group=[s for s in samples if s[0]==phase]
            print('play' if phase else 'loading',len(group),'queried',sum(s[-1] for s in group),'passed')
            for forward in (True,False):
                delay=[]
                for _,key,time,ahead,passed in group:
                    if passed and (ahead>=0)==forward:
                        next_ready=next((t for t in residents.get(key,[]) if t>=time),None)
                        if next_ready:delay.append((next_ready-time)/1e6)
                if delay:print('center ahead',forward,len(delay),'matched, median ms until publish',statistics.median(delay))
        print('after play, tile crossings and hits',crossings,hits)
        # A one-second COST window can straddle the opaque loading screen.
        costs=costs[1:]
        if costs:
            print('logged windows, frames, saved draws, cover frames',len(costs),
                  *(sum(c[k] for c in costs) for k in ('frames','savedCalls','coverFrames')))
if __name__=='__main__':
    for folder in sys.argv[1:]:measure(folder)
