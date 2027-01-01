"""Local preflight. Run from the source root with an extracted Android preview folder.
Saved traces describe the archived build only. No APK or emulator is launched.
"""
from pathlib import Path
import subprocess,sys,math,statistics
def percentile(v,p=.95):
 return round(sorted(v)[math.ceil(p*len(v))-1],2)
def route(path):
 lanes={}
 for line in path.read_text().splitlines():
  if 'QTRACE ' not in line:continue
  a=line.split('QTRACE ')[1].split()
  if a[-1]!='live' or not a[1].isdigit():continue
  request,queued,start,end=map(int,a[2:6])
  assert request<=queued<=start<=end
  lanes.setdefault(a[0],[]).append(((start-queued)/1e6,(end-start)/1e6,a[1]))
 for name in ('direct','decode','stage'):
  rows=lanes[name]
  print(path.name,name,len(rows),'queue p95, work p95 ms',percentile([r[0] for r in rows]),percentile([r[1] for r in rows]),'max queue cell',max(rows)[2])
def main():
 folder=Path(sys.argv[1])
 subprocess.run(['bash','-n','smoke.sh'],check=True)
 for p in ('mobile.py','gait.py','apparel.py','footprobe.py'):
  compile(Path(p).read_text(),p,'exec')
 subprocess.run([sys.executable,'recovery_checks.py'],check=True)
 for tag in ('control','Dhara'):route(folder/(tag+'-route.txt'))
 pairs=[folder/(tag+'-step-'+flag+'.txt') for tag in ('reverse','side','diag') for flag in ('true','false')]
 subprocess.run([sys.executable,'feet.py',*pairs],check=True)
 print('Local checks only. Android integration, gameplay and sustained soak still required.')
if __name__=='__main__':main()
