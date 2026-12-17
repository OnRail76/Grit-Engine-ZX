"""CPU-level regression + nominal T-states, real Z80 instructions via SkoolKit 10.2."""
from pathlib import Path
import sys, random, json
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from tools.z80asm import Asm
from core.stream import *
from skoolkit.simulator import Simulator
from skoolkit.pagingtracer import Memory

def run():
    rng=random.Random(1976)
    src=(ROOT/'core/z80/stream/scanline.asm').read_text()+'\n'+(ROOT/'core/z80/stream/ay_delta.asm').read_text()
    existing=(ROOT/'core/z80/zx128/render.asm').read_text()
    reference=existing[existing.index('grit128_mask_run:'):existing.index('; DE=clean background')]
    src+='\n'+reference
    assembler=Asm()
    org,blob=assembler.assemble("ORG 0x8000\n"+src)
    sym=assembler.sym
    ntests=0; measures={}
    def write(m,addr,data):
        for i,b in enumerate(data): m[addr+i]=b
    def read(m,addr,size): return bytes(m[addr+i] for i in range(size))
    def call(m,name,regs,tracer=None):
        nonlocal ntests
        write(m,org,blob); write(m,0xBFF0,b'\x00\xBF')
        sim=Simulator(m,registers={**regs,'SP':0xBFF0,'PC':sym[name]})
        if tracer: sim.set_tracer(tracer)
        sim.run(stop=0xBF00)
        assert sim.registers[12]==0xBFF2
        ntests+=1
        return sim.registers[25]
    for phase in (1,2,4,8):
        for width in (1,8,16,28,32):
            for case in range(40):
                m=[0]*65536
                row=rng.randbytes(width); edge=rng.randrange(1<<phase)
                write(m,0x9000,b'\xAA'+row+b'\x55')
                t=call(m,'grit_shift_left'+str(phase),{'A':edge,'B':width,'HL':0x9000+width})
                assert read(m,0x9000,width+2)==b'\xAA'+shift_row(row,phase,edge)+b'\x55'
                if width==28: measures[f'shift_{phase}px_28bytes']=t
    for base in (0x4000,0xC000):
        for count in (1,16,64,128):
            for name in ('grit_present28','grit_present28_reference'):
                m=[0]*65536 if base==0x4000 else Memory(out7ffd=7)
                rows=list(range(count)); table=row_table(rows,2,28,base)
                pixels=rng.randbytes(28*count)
                write(m,0x9000,pixels); write(m,0xA000,table)
                write(m,base,b'\xAD'*6912)
                t=call(m,name,{'HL':0x9000,'IX':0xA000,'A':count})
                expected=bytearray(b'\xAD'*6912)
                for i,y in enumerate(rows):
                    off=screen_address(y,2,base)-base
                    expected[off:off+28]=pixels[i*28:i*28+28]
                assert read(m,base,6912)==bytes(expected)
                assert read(m,0x9000,len(pixels))==pixels
                if base==0xC000:
                    assert bytes(m.banks[5][:6912])==bytes(6912)
                    assert bytes(m.banks[7][:6912])==bytes(expected)
                measures[f'{name}_{base:04x}_{count}rows']=t
    for width in (1,8,16,28,32):
        for case in range(40):
            m=[0]*65536
            bg=rng.randbytes(width); keep=rng.randbytes(width)
            ink=bytes(b & ~k for b,k in zip(rng.randbytes(width),keep))
            write(m,0x9000,b'\xAA'+bg+b'\x55')
            write(m,0x9100,keep);write(m,0x9200,ink)
            t=call(m,'grit_mask_planes',{'HL':0x9001,'DE':0x9100,'IX':0x9200,'B':width})
            assert read(m,0x9000,width+2)==b'\xAA'+bytes((a&b)|c for a,b,c in zip(bg,keep,ink))+b'\x55'
            if width==28: measures['mask_planes_28bytes']=t
            m2=[0]*65536
            write(m2,0x9000,b'\xAA'+bg+b'\x55')
            write(m2,0x9100,bytes(v for pair in zip(keep,ink) for v in pair))
            t2=call(m2,'grit128_mask_run',{'HL':0x9001,'DE':0x9100,'B':width})
            assert read(m2,0x9000,width+2)==read(m,0x9000,width+2)
            if width==28: measures['mask_interleaved_GRIT21_28bytes']=t2
    for height in (1,16,24,192):
        for case in range(32):
            m=[0]*65536
            vals=[rng.randrange(65536) for _ in range(height)]
            write(m,0x9000,b'\xAA'+b''.join(v.to_bytes(2,'big') for v in vals)+b'\x55')
            t=call(m,'grit_rotate_pattern16',{'HL':0x9001,'B':height})
            expected=b'\xAA'+b''.join(((v<<1|v>>15)&65535).to_bytes(2,'big') for v in vals)+b'\x55'
            assert read(m,0x9000,2*height+2)==expected
            if height==16: measures['rotate_pattern16_16rows']=t
    class AY:
        def __init__(self): self.events=[]
        def write_port(self,registers,port,value,offset): self.events.append((port,value))
    for count in (0,1,2,11,14):
        tr=AY(); m=[0]*65536
        pairs=[(i,rng.randrange(256)) for i in range(count)]
        write(m,0x9000,bytes(v for pair in pairs for v in pair))
        t=call(m,'grit_ay_write_pairs',{'A':count,'HL':0x9000},tr)
        assert tr.events==[e for i,v in pairs for e in ((0xFFFD,i),(0xBFFD,v))]
        measures[f'AY_{count}_pairs']=t
    for phase in range(8):
        for case in range(40):
            row=rng.randbytes(29)
            v=int.from_bytes(row,'big')
            expected=((v<<phase)>>(8)) & ((1<<224)-1)
            assert compose_row(row,phase,28)==expected.to_bytes(28,'big')
    assert not aabb(0,0,8,8,8,0,8,8)
    assert aabb(-2,0,8,8,5,0,8,8)
    assert not aabb(254,0,8,8,0,0,8,8)
    assert ay_delta(bytes(14),bytes([0]*13+[9]))==[(13,9)]
    assert phase_cache([bytes(range(29))])[0]==bytes(range(28))
    result={'cpu_tests':ntests,'host_phase_cases':320,'host_extra_checks':5,'asm_bytes':len(blob),'nominal_tstates':measures,'note':'No contention, no ULA timing/IRQ test for new routines; bank7 mapping tested with Memory.'}
    print(json.dumps(result,indent=2))
if __name__=='__main__': run()
