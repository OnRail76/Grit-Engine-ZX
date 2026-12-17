"""Profile user-supplied snapshot privately; no original code/assets included.
Usage: python profile_snapshot.py menu.z80 450 result.json
Use the supplied TAP privately to create snapshot (see README).
Result includes executed instruction mnemonics; do not redistribute full trace.
CPU-only instrumentation; no contention/ULA rendering. Fixed 69888-tstate
input schedule for both machines, matching recorded study.
"""
import sys,json,collections
from skoolkit.simulator import Simulator
from skoolkit.snapshot import Snapshot
from skoolkit.simutils import from_snapshot
from skoolkit.trace import Tracer,disassemble
s0=Snapshot.get(sys.argv[1])
s=from_snapshot(Simulator,s0)
from skoolkit.pagingtracer import Memory
writes=collections.Counter(); examples={}; phase=0; current=0
def log(k,v):
 if isinstance(k,int):
  region = 'bitmap' if 0x4000<=k<0x5800 else 'attrs' if 0x5800<=k<0x5b00 else 'buffer' if 0x8200<=k<0x9c00 else 'other'
  key=(phase,current,region)
  writes[key]+=1
  if key not in examples: examples[key]=[k,v]
class Track(list):
 def __setitem__(self,k,v):
  log(k,v); super().__setitem__(k,v)
class Track128(Memory):
 def __setitem__(self,k,v):
  log(k,v); super().__setitem__(k,v)
if isinstance(s.memory,Memory):
 old=s.memory; m=Track128(old.banks,old.o7ffd,old.machine)
else: m=Track(s.memory)
s.memory=m; s.create_opcodes()
class Probe(Tracer):
 def __init__(self):
  super().__init__(s,s0.border,s0.out7ffd,s0.outfffd,list(s0.ay),s0.outfe,False)
  self.port_log=collections.Counter()
  self.inputs=collections.Counter()
  self.phase=0
 def read_port(self,r,p):
  self.inputs[(r[24],p)] += 1
  if p&1: return 0 if p&255==31 else 255
  v=255
  # hold 0 then release; choose keyboard 3 for helicopter before 0
  if self.phase==0 and not p & 0x0800: v &= 251
  if self.phase==1 and not p & 0x1000: v &= 254
  if self.phase>=3 and not p & 0x8000: v &= 254 # space
  return v
 def write_port(self,r,p,v,off):
  self.port_log[(r[24],p,v if p in (0x7ffd,0xfffd) else 0)] += 1
  super().write_port(r,p,v,off)
tr=Probe();s.set_tracer(tr)
r=s.registers; pc=r[24]; counts=collections.Counter(); samples={}; timings=collections.Counter(); ranges={}; instructions={}; flow=collections.Counter()
# collect natural execution after menu; detect likely write via destination registers and opcodes
t0=r[25]; stop=t0+69888*int(sys.argv[2]); nextint=((r[25]+s.frame_duration-s.int_active)//s.frame_duration)*s.frame_duration; frame=-1
while r[25]<stop:
 t=r[25]; f=(t-t0)//69888
 tr.phase=0 if f<10 else 1 if f<22 else 2 if f<65 else 3
 if f!=frame:
  frame=f
  pass
 phase=tr.phase; pc=r[24]; current=pc; op=m[pc]; counts[(tr.phase,pc)]+=1
 if pc not in instructions: instructions[pc]=disassemble(m,pc)[0]
 # capture first register state at each executed address
 if pc not in samples: samples[pc]=list(r[:26])
 s.opcodes[op]()
 timings[pc]+=r[25]-t
 if r[25]>=nextint:
  if r[25]<nextint+s.int_active:
   if r[26]: s.accept_interrupt(r,m,pc)
  else: nextint+=s.frame_duration
 if r[24]!=pc: flow[(pc,r[24])]+=1
out={'pc':r[24],'tstates':r[25]-t0,'ports':[[*k,v] for k,v in tr.port_log.most_common(100)],'inputs':[[*k,v] for k,v in tr.inputs.most_common(100)],'hits':[[p,pc,c] for (p,pc),c in counts.items()],'ins':instructions,'samples':samples,'times':timings,'flow':[[*k,v] for k,v in flow.items()],'writes':[[*k,v,*examples[k]] for k,v in writes.items()]}
json.dump(out,open(sys.argv[3],'w'))
print('end',hex(r[24]),'tstates',out['tstates'],'unique',len(instructions),'ports',out['ports'][:20])
for pc,t in timings.most_common(45): print(hex(pc),instructions[pc],t)
