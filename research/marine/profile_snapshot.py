"""Trace a locally owned post-load snapshot. Outputs numeric metadata only."""
import collections,json,sys
from skoolkit.simulator import Simulator
from skoolkit.snapshot import Snapshot
from skoolkit.simutils import from_snapshot
from skoolkit.trace import Tracer

TARGETS=(0x9fe1,0xba50,0xbb2c,0xbb89,0xbbfb,0xbc8a,0xab7c,0xbe75,0xa6ac,
         0xb396,0xb3c4,0xaa5b,0xabf2,0xbc7c,0x6406,0xc1db,0xd323,0xd327)
def run(path,frames):
    snap=Snapshot.get(path);s=from_snapshot(Simulator,snap);m=s.memory;r=s.registers
    counts=collections.Counter();ports=collections.Counter();pages=collections.Counter()
    class Probe(Tracer):
        phase=0
        def read_port(self,r,p):
            if p&1:return 0 if p&255==31 else 255
            v=255
            if self.phase<2 and not p&0x0800:v&=254 # 1, initiate
            if self.phase>=3 and not p&0x2000:v&=254 # P
            if self.phase>=3 and not p&0x8000:v&=254 # SPACE
            return v
        def write_port(self,r,p,v,off):
            ports[p]+=1
            if p==0x7ffd:pages[v]+=1
            super().write_port(r,p,v,off)
    tr=Probe(s,snap.border,snap.out7ffd,snap.outfffd,list(snap.ay),snap.outfe,False)
    s.set_tracer(tr)
    t0=r[25];stop=t0+s.frame_duration*frames
    nextint=((r[25]+s.frame_duration-s.int_active)//s.frame_duration)*s.frame_duration
    irqs=0
    while r[25]<stop:
        f=(r[25]-t0)//s.frame_duration
        tr.phase=0 if f<10 else 1 if f<22 else 2 if f<65 else 3
        pc=r[24];counts[pc]+=1;s.opcodes[m[pc]]()
        if r[25]>=nextint:
            if r[25]<nextint+s.int_active:
                if r[26] and s.accept_interrupt(r,m,pc):irqs+=1
            else:nextint+=s.frame_duration
    return {'intervals':frames,'frame_duration':s.frame_duration,'tstates':r[25]-t0,
            'simulator_opcode_steps':sum(counts.values()),'unique_pc':len(counts),
            'accepted_irqs':irqs,'end_pc':f'{r[24]:04X}',
            'hits':{f'{p:04X}':counts[p] for p in TARGETS},
            'port_writes':{f'{p:04X}':v for p,v in sorted(ports.items())},
            'page_values':dict(sorted(pages.items()))}
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2])),indent=2))
