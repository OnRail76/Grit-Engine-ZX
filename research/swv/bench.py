"""SWV original GRIT routines: real instruction tests, nominal T-states."""
from pathlib import Path
import sys,random,json
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from core.ring import MirroredRows,tile_scanline
from core.stream import row_table,screen_address
from tools.z80asm import Asm
from skoolkit.simulator import Simulator
from skoolkit.pagingtracer import Memory

def run():
    rng=random.Random(76);asm=Asm()
    origin,code=asm.assemble('ORG 0x7000\n'+(ROOT/'core/z80/ring/ring.asm').read_text())
    sym=asm.sym; tests=0; measures={}
    def write(m,a,data):
        for i,b in enumerate(data):m[a+i]=b
    def read(m,a,n):return bytes(m[a+i] for i in range(n))
    def call(m,name,regs):
        nonlocal tests
        write(m,origin,code);write(m,0xbff0,b'\x00\xbf')
        s=Simulator(m,registers={**regs,'PC':sym[name],'SP':0xbff0})
        s.run(stop=0xbf00)
        assert s.registers[12]==0xbff2
        tests+=1
        return s.registers,s.registers[25]
    for base in (0x8000,0x8100):
        for index in range(193):
            m=[0]*65536
            r,t=call(m,'grit_ring_prev24',{'HL':base+24*index,'DE':base})
            assert r[6]*256+r[7]==base+24*((index-1)%193)
            measures['ring_step_wrap' if index==0 else 'ring_step_regular']=t
    for target in (0x8000,0x9000):
        for trial in range(100):
            m=[0]*65536;row=rng.randbytes(24)
            write(m,0x6100,row)
            mirror=target+4632
            write(m,target-1,b'\xaa'+bytes(24)+b'\x55')
            write(m,mirror-1,b'\xaa'+bytes(24)+b'\x55')
            _,t=call(m,'grit_ring_write24',{'HL':0x6100,'DE':target,'IX':mirror})
            assert read(m,target-1,26)==b'\xaa'+row+b'\x55'
            assert read(m,mirror-1,26)==b'\xaa'+row+b'\x55'
            measures['ring_write_two_rows']=t
    for base in (0x4000,0xc000):
        for n in (1,16,64,128,192):
            for name in ('grit_ring_present24','grit_ring_present24_reference'):
                m=[0]*65536 if base==0x4000 else Memory(out7ffd=7)
                actual=rng.randbytes(n*24);write(m,0x8000,actual)
                write(m,base,b'\x55'*6912);write(m,0xb400,row_table(range(n),0,24,base))
                _,t=call(m,name,{'HL':0x8000,'IX':0xb400,'A':n})
                expect=bytearray(b'\x55'*6912)
                for y in range(n):
                    offset=screen_address(y,0,base)-base
                    expect[offset:offset+24]=actual[y*24:y*24+24]
                assert read(m,base,6912)==bytes(expect)
                if base==0xc000:
                    assert bytes(m.banks[5][:6912])==bytes(6912)
                    assert bytes(m.banks[7][:6912])==bytes(expect)
                measures[f'{name}_{base:04x}_{n}']=t
    for n in (1,4,8,12):
        for trial in range(50):
            m=[0]*65536;tiles=[rng.randbytes(32) for i in range(12)]
            ids=[rng.randrange(12) for i in range(n)];y=rng.randrange(16)
            for i,tile in enumerate(tiles):write(m,0xa800+i*32,tile)
            write(m,0xb400,b''.join((0xa800+i*32+y*2).to_bytes(2,'little') for i in ids))
            write(m,0x9000,b'\xaa'+bytes(n*2)+b'\x55')
            _,t=call(m,'grit_tileline16',{'IX':0xb400,'DE':0x9001,'A':n})
            assert read(m,0x9000,n*2+2)==b'\xaa'+tile_scanline(tiles,ids,y)+b'\x55'
            measures[f'tileline_{n}tiles']=t
    for width in (1,3,4,8,24):
        for height in (1,8,16,32):
            for trial in range(20):
                m=[0]*65536;src=rng.randbytes(height*24);dst=rng.randbytes(height*24)
                x=rng.randrange(25-width);write(m,0x8000,src);write(m,0x9000,dst)
                _,t=call(m,'grit_restore_rect24',{'HL':0x8000+x,'DE':0x9000+x,'C':width,'A':height})
                expected=bytearray(dst)
                for row in range(height):
                    off=row*24+x;expected[off:off+width]=src[off:off+width]
                assert read(m,0x9000,len(dst))==expected
                assert read(m,0x8000,len(src))==src
                if width==4:measures[f'restore_4x{height}']=t
    # Compare against a literal logical viewport scroll: move 191 packed rows
    # downward using LDDR, then write the exposed row (same single-plane output).
    # LDDR nominal 21*N-5; LDIR 21*N-5. Excludes setup/RET.
    measures['naive_191_rows_move_only']=21*191*24-5
    print(json.dumps({'cpu_tests':tests,'asm_bytes':len(code),'nominal_tstates':measures,'note':'No contention; original reference movement cost computed, not emulated. Native routine tests use SkoolKit CPU.'},indent=2))
if __name__=='__main__':run()
