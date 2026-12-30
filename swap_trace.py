"""Keep anonymous timing summaries only. Read atrace from the disposable AVD."""
import re,statistics,sys
from collections import defaultdict
from pathlib import Path
log=Path(sys.argv[1]).read_text()
tid=re.findall(r'SUBMIT tid=(\d+)',log)
if not tid:
    print('GL thread unavailable')
    sys.exit()
stack=[]
durations=defaultdict(list)
for line in sys.stdin:
    m=re.search(r'-(\d+)\s+.*?\s(\d+\.\d+): tracing_mark_write:\s*(.*)',line)
    if not m or m[1]!=tid[-1]:continue
    now=float(m[2]);event=m[3]
    if event.startswith('B|'):
        stack.append((event.split('|',2)[-1],now))
    elif event.startswith('E') and stack:
        label,start=stack.pop()
        for name in ('eglSwapBuffers','dequeueBuffer','queueBuffer','waitForFence','waitForever','drawFrame'):
            if label.lower().startswith(name.lower()):
                durations[name].append((now-start)*1000)
                break
for label,t in sorted(durations.items()):
    print(label,'n',len(t),'median/p95 ms',round(statistics.median(t),3),round(sorted(t)[int(.95*len(t))],3))
if not durations.get('eglSwapBuffers'):
    print('eglSwapBuffers not exposed. Queue times are not a swap duration.')
