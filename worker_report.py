"""Time each matched first cell through render adoption, including queue backpressure."""
import sys,re,statistics as st
from pathlib import Path
from rival_report import trial,pct
def report(path,tickets):
    trial(path)
    data=Path(path).read_text()
    starts=[(int(t),s) for s,t in re.findall(r'RAIL (\d+),(\d+),',data)]
    jobs={}
    for row in re.findall(r'QTRACE ([^\n]+)', data):
        lane,n,r,q,b,e,a,free,out,t,prio,state=row.split()
        assert int(t)==tickets
        jobs[lane,int(r)]=(int(q),int(b),int(e),n,int(a),int(free),int(out),prio,state)
    print('jobs',len(jobs),'generation invalidations',sum(j[-1]=='invalid' for j in jobs.values()))
    assert jobs
    phases={}
    cells={}
    for line in data.splitlines():
        if 'CELL_PHASE ' in line:
            n,r,d,b,c,s,e=line.split('CELL_PHASE ')[1].split()
            phases[n]=list(map(int,(r,d,b,c,s,e)))
        if 'CELL_WAIT ' not in line:continue
        n,_,use=line.split('CELL_WAIT ')[1].split()
        if n not in phases:continue
        r,d,b,c,s,e=phases[n]
        if not starts[0][0]<=r<=starts[-1][0] or ('decode',r) not in jobs:continue
        segment=next(g for tm,g in reversed(starts) if tm<=r)
        q,begin,end,name,a,free,out,prio,state=jobs['decode',r]
        key=segment,n,prio
        if key in cells:continue
        adopt=e+int(use.split('=')[1])*1000
        cells[key]=[(x-r)/1e6 for x in (d,b,e,adopt)]+[a,free,out]
    print('slow requests, segment/tile/class and dispatch/read/ready/adopt ms, ahead/free/completed')
    for k in sorted(cells,key=lambda k:-cells[k][1])[:3]:
        print(k,*map(round,cells[k]))
    return cells
if __name__=='__main__':
    assert len(sys.argv)==5
    runs=[report(p,t) for p,t in zip(sys.argv[1:],(2,3,3,2))]
    shared=set.intersection(*map(set,runs))
    print('common',len(shared))
    for run in runs:
        print('median/p95 dispatch, read start, ready, adopted ms',*[tuple(round(f(v)) for f in (st.median,lambda z:pct(z,.95))) for v in zip(*(run[k][:4] for k in shared))])
