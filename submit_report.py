"""Offline replay of telemetry from smoke.sh. All CPU/wall figures are us/frame.
Each sample is a window mean. Palette and animation may include a prepass
outside object submission, so these are overlapping measures. Never sum them.
"""
from pathlib import Path
from statistics import median
import re,sys
for directory in sys.argv[1:]:
    d=Path(directory)
    for name in ('Dhara-route','Dhara-turn'):
        text=(d/(name+'.txt')).read_text().split('PAGE 2')[-1]
        def values(key):
            return [dict((k,int(v)) for k,v in re.findall(r'(\w+)=(\d+)',line))
                    for line in text.splitlines() if ' '+key+' ' in line]
        samples=values('SUBMIT')
        if 'route' in name:samples=samples[-5:]
        else:samples=samples[1:]
        if not samples:continue
        print(d.name,name,len(samples),'windows',sum(s['frames'] for s in samples),'frames')
        keys=('issueWall','issueCpu','pose','palette','resolve')
        print('median us/frame',[(k,median(s[k] for s in samples)) for k in keys])
        print('wall minus CPU, not isolated wait',median(s['issueWall']-s['issueCpu'] for s in samples))
        fence=[int(m) for m in re.findall(r'WORKER .*?fenceUs=(\d+)',text)]
        if fence: print('background fence us count, median, max',len(fence),median(fence),max(fence))
    print((d/'swap.txt').read_text().strip())
