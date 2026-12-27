"""Report only the game's 3D SurfaceView bins, excluding HUD and system layers."""
import re,sys
stats=open(sys.argv[1]).read()
layer=next(l for l in stats.split('layerName = ') if l.startswith('SurfaceView') and 'game.dhara' in l.splitlines()[0])
fps=float(re.search(r'averageFPS = ([0-9.]+)',layer)[1])
hist=layer.split('present2present histogram is as below:')[1].strip().splitlines()[0]
samples=[int(k) for k,v in re.findall(r'(\d+)ms=(\d+)',hist) for _ in range(int(v))]
assert len(samples)>24
samples.sort()
print('World layer',sys.argv[1],fps,'fps',len(samples),'present gap histogram ms p50 p95 p99',*(samples[(len(samples)*p-1)//100] for p in (50,95,99)))
if 'light' in sys.argv[1] or 'reference' in sys.argv[1]:assert fps>=8
