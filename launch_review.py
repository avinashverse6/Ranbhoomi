"""Offline comparison of two extracted Android preview archives. No device access.
Times start at CELL_REQUEST 166. FRAME_OK is an application marker, not a display timestamp.
"""
import sys, wave, struct, tempfile, subprocess
from pathlib import Path
import datetime as dt,statistics as st
def read(f):
 rows=f.read_text(errors='ignore').splitlines()
 def t(l):return dt.datetime.strptime(l.split()[1],'%H:%M:%S.%f')
 hits=[l for l in rows if 'QTRACE direct 167 ' in l]
 if not hits:return
 h=hits[-1];pid=h.split()[2];rows=[l for l in rows if len(l.split())>3 and l.split()[2]==pid]
 def at(name):return next(t(l) for l in rows if name in l)
 try:
  first=at('CELL_REQUEST 166')
  q=h.split('QTRACE ')[1].split()
  return (pid,q[2]),[(int(q[4])-int(q[3]))/1e6,*[(at(x)-first).total_seconds()*1000 for x in ('ENTER_AT','FRAME_OK')],int(any('QTRACE portrait' in l for l in rows))]
 except StopIteration:pass
def comp(x,y):
 pairs={}
 for f in Path(x).glob('*.txt'):
  g=Path(y)/f.name
  if not g.exists() or f.name.startswith('control'):continue
  a,b=read(f),read(g)
  if a and b:pairs[b[0]]=(a[1],b[1])
 if not pairs:raise ValueError('No matched startup traces')
 print(len(pairs),'matched launches. Median ms: queue, ENTER_AT, FRAME_OK. Last column: portrait jobs.')
 for side in zip(*pairs.values()):
  print([round(st.median(z),1) for z in list(zip(*side))[:3]],sum(z[3] for z in side))

def audio():
 # Bake into a throwaway folder. No changes to the working tree or shipping files.
 with tempfile.TemporaryDirectory() as tmp:
  subprocess.run([sys.executable,str(Path(__file__).with_name('foley.py').resolve())],cwd=tmp,check=True)
  clips=set()
  for i in range(11):
   with wave.open(str(Path(tmp)/'out/mobile'/f'cue{i}.wav'),'rb') as w:
    if (w.getnchannels(),w.getsampwidth(),w.getframerate())!=(1,2,24000):raise ValueError(i)
    pcm=w.readframes(w.getnframes())
    if not pcm or pcm in clips:raise ValueError(i)
    peak=max(map(abs,struct.unpack('<%dh'%(len(pcm)//2),pcm)))
    if not 0<peak<32767:raise ValueError(i)
    clips.add(pcm)
  print(len(clips),'distinct non-silent PCM effects. Playback requires a separate Android check.')
if __name__=='__main__':
 comp(*sys.argv[1:])
 audio()
