"""Overlap by lane. Decoder and producer times run concurrently, never sum across lanes."""
import re,sys
from collections import Counter
from pathlib import Path
for f in sys.argv[1:]:
 data=Path(f).read_text()
 rail=list(map(int,re.findall(r'RAIL \d+,(\d+)',data)))
 tasks=[]
 for line in re.findall(r'QTRACE ([^\n]+)',data):
  lane,n,r,q,b,e,a,free,out,t,prio,state=line.split()
  tasks.append((lane,n,int(r),int(b),int(e),prio,state))
 phases={int(v[1]):tuple(map(int,v[2:])) for v in (line.split() for line in re.findall(r'CELL_PHASE (\d+ [\d ]+)',data))}
 for startup in (True,False):
  items=sorted(((p[1]-r,r) for r,p in phases.items() if r<=rail[-1] and (r<rail[0])==startup),reverse=True)[:10]
  if not items:continue
  stats=Counter()
  for duration,r in items:
   stats['total']+=duration
   stop=phases[r][1]
   for lane,name,req,b,e,priority,state in tasks:
    span=min(stop,e)-max(b,r)
    if span<=0:continue
    if lane=='decode':
     if req in phases:
      wait=max(0,min(stop,phases[req][1])-max(b,r))
      stats['permit']+=wait
      stats['decode']+=span-wait
     continue
    stats['stage' if lane=='stage' else 'direct']+=span
    if priority=='warm':stats['warm']+=span
  print(Path(f).stem,'startup' if startup else 'route',len(items),{k:round(v/len(items)/1e6,1) for k,v in stats.items()})
