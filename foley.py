"""Bake original nonmusical foley. Short band-limited noise bursts, no recordings."""
import math, random, struct, wave, pathlib
root=pathlib.Path("out/mobile")
root.mkdir(parents=True,exist_ok=True)
rate=24000
# onset, decay, spectral smoothing, gain
banks=[
 [(0,.032,.10,.9),(.012,.046,.68,.19)], # foot
 [(0,.022,.13,1),(.009,.012,.83,.32),(.091,.031,.08,.82)], # hoof pair
 [(0,.033,.07,1),(.003,.016,.49,.24)], # fist
 [(0,.055,.38,.47),(.055,.049,.92,.26)], # blade
 [(0,.075,.16,.56),(.038,.034,.44,.32)], # staff-like swish
 [(0,.068,.065,1),(.018,.04,.25,.29)], # heavy
 [(0,.013,.99,.66),(.009,.061,.27,.44),(.031,.017,.62,.21)], # string snap
 [(0,.11,.08,.74),(.097,.083,.11,.47),(.18,.057,.17,.26)], # horse breath
 [(0,.026,.37,.57),(.026,.052,.09,.81)], # contact
 [(0,.035,.65,.45),(.042,.025,.86,.29),(.077,.032,.52,.15)], # halo
 [(0,.055,.095,.91),(.028,.018,.37,.44),(.072,.032,.19,.28)] # crest
]
for index,bursts in enumerate(banks):
 rng=random.Random(430+index)
 samples=[0.]*int(rate*max(t+6*d for t,d,_,_ in bursts))
 for t,d,k,a in bursts:
  low=slow=0
  for i in range(int(rate*t),len(samples)):
   x=i/rate-t
   low+=k*(rng.uniform(-1,1)-low)
   slow+=.019*(low-slow)
   samples[i]+=a*(low-slow)*min(1,max(0,x*600))*math.exp(-x/d)
 gain=22500/max(map(abs,samples))
 with wave.open(str(root/f"cue{index}.wav"),"wb") as w:
  w.setparams((1,2,rate,0,"NONE",""))
  w.writeframes(struct.pack("<%dh"%len(samples),*(round(v*gain) for v in samples)))
