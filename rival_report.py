"""Compare only common in-route cell demand by segment, identifier and priority.
Raw presentation intervals exclude discontinuities between route segments.
Resident GL payload estimates exclude driver allocation and native overhead.
"""
import math, re, sys, statistics
from pathlib import Path
def pct(a, p):
    return sorted(a)[math.ceil(len(a)*p)-1]
def trial(file):
    data=Path(file).read_text()
    rows=[list(map(int,t.split(','))) for t in re.findall(r'RAIL ([0-9,]+)',data)]
    assert len(rows)==int(re.search(r'TRIAL_FILE_OK (\d+)',data)[1])
    gaps=[]
    for a,b in zip(rows,rows[1:]):
        if a[0]==b[0] and b[2]>a[2]>0:gaps.append((b[2]-a[2])/1e6)
    demand={(i,int(t)):kind for i,t,kind in re.findall(r'CELL_REQUEST (\d+) (\d+) (warm|demand)',data)}
    times={}
    for i,t,d,r,de,st,end in re.findall(r'CELL_PHASE (\d+) (\d+) (\d+) (\d+) (\d+) (\d+) (\d+)',data):
        t,d,r,de,st,end=map(int,(t,d,r,de,st,end))
        if not rows[0][1]<=t<=rows[-1][1] or (i,t) not in demand:continue
        seg=next(row[0] for row in reversed(rows) if row[1]<=t)
        times.setdefault((seg,i,demand[i,t]),[(end-t)/1e6,(r-t)/1e6,(de-r)/1e6,(end-de)/1e6])
    transfers=set(re.findall(r'RIVAL_IMAGE (true|false) (\d+) (rival_\w+)',data))
    mem=list(map(int,re.search(r'PSS snapshots KiB \[([0-9, ]+)\]',data)[1].split(',')))
    print(Path(file).name,'resident rival payload',sum(int(v) for _,v,_ in transfers),
          'cell groups',len(times),'PSS KiB',max(mem),statistics.median(mem),
          'texture peak',max(a[10] for a in rows))
    if gaps:
        print('present Hz, p50/95/99, >50ms %',*[round(v,2) for v in
            [1000/statistics.mean(gaps),pct(gaps,.5),pct(gaps,.95),pct(gaps,.99),100*sum(g>50 for g in gaps)/len(gaps)]])
    return times
if __name__=='__main__':
    if len(sys.argv)==5:
        for path,packed in zip(sys.argv[1:],(True,False,False,True)):
            found=set(re.findall(r'RIVAL_IMAGE (true|false) (\d+) (rival_\w+)',Path(path).read_text()))
            assert len(found)==3 and all((kind=='true')==packed and int(n)==(1398128 if packed else 5592404) for kind,n,_ in found),found
    runs=[trial(f) for f in sys.argv[1:]]
    common=set.intersection(*map(set,runs))
    print('common',len(common),'median ready / queued / decoded / staged ms')
    if common:
        for run in runs:
            print(*[round(statistics.median(run[k][j] for k in common),2) for j in range(4)])
