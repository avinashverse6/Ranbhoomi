"""Compare pairs within each loaded shoe interval, skipping transitions and swing."""
import sys,statistics,math
for file in sys.argv[1:]:
 rows=[]
 # Some AVD log buffers retain the preceding process across logcat -c.
 lines=[line for line in open(file) if 'SOLE ' in line]
 pid=lines[-1].split()[2] if lines else None
 for line in lines:
  if line.split()[2]!=pid:continue
  a=line.split('SOLE ')[-1].split()
  rows.append((int(a[0]),a[1],*map(float,a[2:])))
 assert rows,file
 print(file,len(rows),'pose gap median ms',round(statistics.median((b[0]-a[0])/1e6 for a,b in zip(rows,rows[1:])),1))
 for clip,centre,width in [('Walk',11,9),('Run',4,4),('LowWalk',11,9)]:
  errors=[]
  for a,b in zip(rows,rows[1:]):
   if not a[1]==b[1]==clip or a[3]<.999 or b[3]<.999:continue
   for foot in range(2):
    def phase(row):return (40*row[2]-centre-foot*20+20)%40-20
    lo,hi=phase(a),phase(b)
    if 'reverse-step-' in file or 'side-step-' in file:lo,hi=sorted((lo,hi))
    if not -width<=lo<hi<=width:continue
    start=6+foot*2
    errors.append(100*math.dist(a[start:start+2],b[start:start+2])/max(.001,math.dist(a[4:6],b[4:6])))
  print(clip,'pairs',len(errors),'median cm per metre',round(statistics.median(errors),2) if errors else 'insufficient')
