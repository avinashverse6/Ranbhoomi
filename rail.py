"""Report raw trial rows, never substitute callbacks for display timestamps."""
import sys,math
rows=[list(map(int,line.split('RAIL ')[1].strip().split(','))) for log in open(sys.argv[1]) for line in log.split(';') if 'RAIL ' in line]
import re
expected=int(re.search(r'TRIAL_FILE_OK (\d+)',open(sys.argv[1]).read())[1])
assert len(rows)==expected,(len(rows),expected)
for p,region in enumerate(['Town','Orchard','Field','Pass','River','Crowd'],1):
 r=[a for a in rows if a[0]==p]
 assert len(r)>3,(p,len(r))
 for j,name in [(1,'callback proxy'),(2,'present')]:
  ts=[a[j] for a in r if a[j]>0]
  gaps=sorted((b-a)*1e-6 for a,b in zip(ts,ts[1:]) if b>a)
  n=len(gaps)
  if n<2:
   print(region,name,'unavailable');continue
  k=math.ceil(n/100)
  print(region,name,n,'gaps',round(1000*n/sum(gaps),2),'Hz, worst 1% Hz',round(k*1000/sum(gaps[-k:]),2),'p50/95/99 ms',*[round(gaps[math.ceil(n*q)-1],2) for q in [.5,.95,.99]],'>50ms',sum(t>50 for t in gaps))
 print(region,'mean thread us, draws, triangles, visible, rejected',*[round(sum(a[i] for a in r)/len(r)/(1000 if i==3 else 1)) for i in [3,6,7,8,9]],'peak texture/buffer bytes, max chunk ns',*[max(a[i] for a in r) for i in [10,11,12]])

uploads=sorted(r[5] for r in rows)
chunks=sorted(r[12] for r in rows if r[12])
for name,v in [('integration',uploads),('chunk',chunks)]:
 if v:print(name,len(v),'p50 p95 p99 max ms',*[round(v[math.ceil(len(v)*q)-1]/1e6,3) for q in [.5,.95,.99,1]],'over 8ms',sum(t>8000000 for t in v))
