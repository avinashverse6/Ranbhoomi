"""Original performance curves baked onto the existing rig, in radians."""
import math
import numpy as np

# Nonuniform timing. A held silhouette at the bow exchange (32/49), then settle.
beats={
 'BowDraw':[(0,0,0),(.14,.036,-.046),(.45,-.075,-.108),(.61,-.081,-.119),(32/49,-.081,-.119),(.72,.048,.038),(.83,.009,-.033),(1,0,0)],
 'CrescentArc':[(0,0,0),(.24,-.075,.14),(.48,.054,-.106),(.66,.135,-.15),(.87,-.021,.015),(1,0,0)],
 'ReedReach':[(0,0,0),(.19,-.11,-.058),(.50,.178,.04),(.67,.131,.06),(.91,-.04,0),(1,0,0)],
 'BellRise':[(0,0,0),(.27,.134,-.096),(.49,-.128,-.068),(.7,.196,.135),(.86,.119,.076),(1,0,0)],
 'JumpLand':[(0,0,0),(.09,.1,-.022),(.33,-.035,.035),(.73,.046,.018),(.8,.075,0),(.872,.192,-.054),(.96,.021,0),(1,0,0)]
}
def lean(clip,t):
 for a,b in zip(beats[clip],beats[clip][1:]):
  if t<=b[0]:
   v=(t-a[0])/(b[0]-a[0])
   v=v*v*(3-2*v)
   return tuple(a[k]+(b[k]-a[k])*v for k in (1,2))
 return 0.,0.

def pivot(world,pitch,roll):
 # Rotation about this joint, inherited once by children, including item sockets.
 c,s=math.cos(pitch),math.sin(pitch)
 u,v=math.cos(roll),math.sin(roll)
 world[:3,:3]=np.array([[u,-v*c,v*s],[v,u*c,-u*s],[0,s,c]])@world[:3,:3]

def animal(clip,bone,t,world):
 phase=t*math.tau
 rest=clip.endswith('Rest')
 if clip.startswith('Tusker'):
  if bone.startswith('Ear'):
   wave=.095*math.sin(phase-.31)+.044*math.sin(phase*2)
   pivot(world,.018*math.sin(phase),wave*(-1 if '-' in bone else 1))
  elif bone.startswith('Trunk'):
   n=int(bone[5:])
   pivot(world,.013*math.sin(phase-.35*n),.009*math.cos(phase-.42*n))
 elif bone=='Head':
  # A soft poll nod lags the stride. Neck and saddle remain in their source tracks.
  size=.019 if rest else .038 if clip.endswith('Trot') else .054
  pivot(world,size*math.sin(phase*2-.48),.018*math.sin(phase-.23))

def tusker(pos,tint):
 # Distinguish the haunches beneath the blanket from the rounded ribcage.
 x,y,z=pos.T
 def bell(a,b,w):return np.exp(-((a-b)/w)**2)
 back=bell(z,-1.03,.39)*bell(y,1.43,.50)
 flank=bell(z,-.54,.26)*bell(y,1.20,.35)
 ridge=bell(z,1.55,.26)*np.clip((y-2.54)/.28,0,1)
 delta=np.zeros_like(pos)
 delta[:,0]=x*(.10*back-.092*flank)
 delta[:,1]=.072*ridge*(1-1.64*bell(x,0,.143))
 delta[:,2]=-.068*back*bell(z,-1.29,.21)
 # Keep foot geometry and the high saddle patch fixed.
 delta*=np.clip((y-.72)/.33,0,1)[:,None]
 tone=1+.065*back-.118*flank-.21*bell(x,0,.185)*bell(z,-1.34,.22)
 tone-=.126*bell(y,.88,.31)
 tone+=.037*np.sin(32*y+3*x)*np.sin(15*z+7*x)
 tint[:,:3]*=tone[:,None]
 return pos+delta
