"""Private 128K trace on user-supplied snapshot; no original assets included.
Usage: python profile_snapshot.py sideb.z80 1200 private.json
The full local instruction trace is for private analysis only.
"""
import sys,json,collections
from pathlib import Path
from skoolkit.simulator import Simulator
from skoolkit.snapshot import Snapshot
from skoolkit.simutils import from_snapshot
from skoolkit.trace import Tracer,disassemble
from skoolkit.pagingtracer import Memory
s0=Snapshot.get(sys.argv[1]); s=from_snapshot(Simulator,s0)
m0=s.memory; writes=collections.Counter(); examples={}; current=0; bank=0
class Track(Memory):
 def __setitem__(self,k,v):
  if k>=0x4000:
   p=5 if k<0x8000 else 2 if k<0xc000 else self.o7ffd&7
   zone='pixel' if (k&0x3fff)<6144 and p in (5,7) else 'attr' if (k&0x3fff)<6912 and p in (5,7) else 'ram'
   key=(bank,current,p,zone)
   writes[key]+=1
   if key not in examples:examples[key]=[k,v]
  super().__setitem__(k,v)
m=Track(m0.banks,m0.o7ffd,m0.machine);s.memory=m;s.create_opcodes()
class Probe(Tracer):
 def __init__(self):
  super().__init__(s,s0.border,s0.out7ffd,s0.outfffd,list(s0.ay),s0.outfe,False)
  self.port_log=collections.Counter(); self.inputs=collections.Counter(); self.frame=0
 def read_port(self,r,p):
  self.inputs[(bank,current,p)]+=1
  if p&1: return 0 if p&255==31 else 255
  v=255
  if 10<=self.frame<25 and not p&0x8000: v &= 254 # SPACE start
  if self.frame>=60 and not p&0x4000: v &= 254 # ENTER (P? row enter L K J H)
  if self.frame>=60 and not p&0x0100: v &= 239 # V fire if mapped
  if self.frame>=60 and not p&0x8000: v &= 254
  return v
 def write_port(self,r,p,v,off):
  self.port_log[(bank,current,p,v if p in (0x7ffd,0xfffd) else 0)]+=1
  super().write_port(r,p,v,off)
tr=Probe();s.set_tracer(tr)
r=s.registers; pc=r[24]; counts=collections.Counter(); samples={}; timings=collections.Counter(); instructions={}; flow=collections.Counter(); pages=collections.Counter()
t0=r[25]; stop=t0+s.frame_duration*int(sys.argv[2]); nextint=((r[25]+s.frame_duration-s.int_active)//s.frame_duration)*s.frame_duration; frame=-1
while r[25]<stop:
 t=r[25];f=(t-t0)//s.frame_duration
 if f!=frame:
  frame=f;tr.frame=f
  pass
 pc=r[24];current=pc;bank=(m.o7ffd&7) if pc>=0xc000 else -1
 op=m[pc];key=(bank,pc);counts[key]+=1
 if key not in instructions: instructions[key]=disassemble(m,pc)[0]
 if key not in samples: samples[key]=list(r[:26])
 s.opcodes[op]();timings[key]+=r[25]-t
 if r[25]>=nextint:
  if r[25]<nextint+s.int_active:
   if r[26]: s.accept_interrupt(r,m,pc)
  else:nextint+=s.frame_duration
 if r[24]!=pc: flow[(bank,pc,r[24])]+=1
out={'pc':r[24],'tstates':r[25]-t0,'ports':[[*k,v] for k,v in tr.port_log.items()],'inputs':[[*k,v] for k,v in tr.inputs.items()],'hits':[[*k,v] for k,v in counts.items()],'ins':[[*k,v] for k,v in instructions.items()],'samples':[[*k,v] for k,v in samples.items()],'times':[[*k,v] for k,v in timings.items()],'flow':[[*k,v] for k,v in flow.items()],'writes':[[*k,v,*examples[k]] for k,v in writes.items()]}
json.dump(out,open(sys.argv[3],'w'))
print('end',hex(r[24]),'tstates',out['tstates'],'unique',len(instructions))
for k,t in timings.most_common(45): print(k,instructions[k],t)
