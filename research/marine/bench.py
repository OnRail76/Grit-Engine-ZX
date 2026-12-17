"""Native original primitives, synthetic data and canaries; no game assets."""
import json,random,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from core.marine import compose_band,band_addresses,present_bands,pack_ground,height_at,ColumnRing
from tools.z80asm import Asm
from skoolkit.simulator import Simulator
from skoolkit.pagingtracer import Memory

def run():
    rng=random.Random(274);a=Asm()
    org,code=a.assemble('ORG 0x7000\n'+(ROOT/'core/z80/marine/bands.asm').read_text())
    checks=0;measures={}
    def write(m,p,b):
        for i,v in enumerate(b):m[p+i]=v
    def read(m,p,n):return bytes(m[p+i] for i in range(n))
    def call(m,name,regs):
        nonlocal checks
        write(m,org,code);write(m,0xbff0,b'\x00\xbf')
        s=Simulator(m,registers={**regs,'PC':a.sym[name],'SP':0xbff0})
        s.run(stop=0xbf00)
        assert s.registers[12]==0xbff2
        checks+=1
        return s.registers,s.registers[25]
    for base in (0x4000,0xc000):
        label=f'{base:04x}'
        def mem():return [0]*65536 if base==0x4000 else Memory(out7ffd=7)
        for mask in range(256):
            m=mem();p,q=rng.randbytes(9),rng.randbytes(9);attr=rng.randrange(256);x=rng.randrange(32)
            before=rng.randbytes(288);write(m,0x9000,before)
            write(m,0x8000,p);write(m,0x8100,q)
            _,t=call(m,'grit_band_mix_cell',{'HL':0x8000,'DE':0x8100,'IX':0x9080+x,'IY':0x9100+x,'BC':attr*256+mask})
            expected=bytearray(before)
            tile=compose_band([p]*32,[q]*32,[mask]*32,[attr]*32)
            for y in range(9):expected[y*32+x]=tile[y*32+x]
            assert read(m,0x9000,288)==expected and read(m,0x8000,9)==p and read(m,0x8100,9)==q
            measures['mix_cell']=t
        for x in range(32):
            m=mem();p=rng.randbytes(9);write(m,0x8000,p);before=rng.randbytes(288);write(m,0x9000,before)
            _,t=call(m,'grit_band_copy_cell',{'HL':0x8000,'IX':0x9080+x,'IY':0x9100+x})
            expected=bytearray(before)
            for y in range(9):expected[y*32+x]=p[y]
            assert read(m,0x9000,288)==expected
            measures['copy_cell']=t
        for n in (1,4,8,16,24):
            bands=rng.sample(range(24),n);payload=rng.randbytes(n*288);initial=rng.randbytes(6912)
            for name in ('grit_band_present','grit_band_present_reference'):
                m=mem();write(m,base,initial);write(m,0x8000,payload)
                write(m,0xb400,b''.join(x.to_bytes(2,'little') for x in band_addresses(bands,base)))
                _,t=call(m,name,{'HL':0x8000,'IX':0xb400,'A':n})
                assert read(m,base,6912)==present_bands(initial,bands,payload)
                assert read(m,0x8000,len(payload))==payload
                if base==0xc000:assert bytes(m.banks[5][:6912])==bytes(6912)
                measures[f'{name}_{label}_{n}']=t
        for width,height in ((1,1),(32,32),(64,16)):
            rows=[rng.randbytes(width) for _ in range(height)];ring=ColumnRing(width,rows)
            for _ in range(width+2):
                column=rng.randbytes(height);m=mem()
                write(m,0x8100,column);write(m,0x8fff,b'\xaa'+ring.data+b'\x55')
                _,t=call(m,'grit_column_write',{'HL':0x8100,'DE':0x9000+ring.head,'BC':height*256+width})
                ring.advance(column);rows=[r[1:]+bytes([v]) for r,v in zip(rows,column)]
                assert read(m,0x8fff,len(ring.data)+2)==b'\xaa'+ring.data+b'\x55'
                assert [ring.row(y) for y in range(height)]==rows
                measures[f'column_{width}x{height}_min']=min(measures.get(f'column_{width}x{height}_min',10**9),t)
                measures[f'column_{width}x{height}_max']=max(measures.get(f'column_{width}x{height}_max',0),t)
        for _ in range(32):
            p=pack_ground(rng.choices(range(9),k=4))
            for x in range(16):
                m=mem();write(m,0x8000,p)
                r,t=call(m,'grit_ground_height4',{'HL':0x8000,'A':x})
                assert r[0]==height_at(p,x)
                measures['height_lookup_min']=min(measures.get('height_lookup_min',10**9),t)
                measures['height_lookup_max']=max(measures.get('height_lookup_max',0),t)
    return {'cpu_tests':checks,'asm_bytes':len(code),'nominal_tstates':measures,'note':'No ULA contention; isolated native execution, not game FPS.'}
if __name__=='__main__':print(json.dumps(run(),indent=2))
