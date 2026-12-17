"""Private verification of three routines on the decompressed supplied tape.
Requires menu snapshot from exact TAP (see README). No code copied out.
"""
import sys
from random import Random
from skoolkit.simutils import from_snapshot
from skoolkit.snapshot import Snapshot
from skoolkit.simulator import Simulator
def run(path):
    snap=Snapshot.get(path); rng=Random(76)
    def init():
        s=from_snapshot(Simulator,snap); m=s.memory
        s.registers[12]=0xbff0; m[0xbff0:0xbff2]=[0x00,0xbf]
        return s,m
    for _ in range(32):
        s,m=init(); vals=[rng.randrange(65536) for _ in range(16)]
        m[0x9300:0x9320]=b''.join(v.to_bytes(2,'big') for v in vals)
        s.registers[6]=0x93;s.registers[7]=0
        s.run(start=0x973b,stop=0xbf00)
        assert bytes(m[0x9300:0x9320])==b''.join(((v<<1|v>>15)&65535).to_bytes(2,'big') for v in vals)
    print('Original: 32 x 16 cyclic 16-bit rotations verified')
    s,m=init()
    pairs=[(int.from_bytes(bytes(m[0xa03e+i:0xa040+i]),'little'),int.from_bytes(bytes(m[0xa040+i:0xa042+i]),'little')) for i in range(0,512,4)]
    assert len(set(d for d,_ in pairs))==128
    for d,src in pairs: assert 0x4000<=d<0x5800 and 0x8000<=src<0x9000
    m[0x8000:0x9000]=rng.randbytes(4096); m[0x4000:0x5800]=[0xaa]*6144
    expected=bytearray(m[0x4000:0x5800])
    for d,src in pairs: expected[d-0x4000:d-0x4000+28]=bytes(m[src:src+28])
    t0=s.registers[25];s.run(start=0xa25e,stop=0xbf00)
    assert bytes(m[0x4000:0x5800])==expected
    print('Original: 128 x 28 row copies verified; nominal T-states:',s.registers[25]-t0)
    for _ in range(32):
        s,m=init(); bg=rng.randbytes(24*32); keep=rng.randbytes(72); ink=bytes(b&~k for b,k in zip(rng.randbytes(72),keep))
        m[0x8000:0x8300]=bg; m[0x9000:0x9048]=keep; m[0x9048:0x9090]=ink
        m[0x9c8d:0x9c8f]=[0xf0,0xbf]
        s.registers[12]=3;s.registers[2]=24;s.registers[4]=0;s.registers[5]=30;s.registers[6]=0x80;s.registers[7]=0;s.registers[8]=0x90;s.registers[9]=0
        s.run(start=0xa9e5,stop=0xbf00)
        expected=bytearray(bg)
        for y in range(24):
            for x in range(3): expected[y*32+x]=(bg[y*32+x]&keep[y*3+x])|ink[y*3+x]
        assert bytes(m[0x8000:0x8300])==expected
    print('Original: 32 synthetic 24x3 masked sprite draws verified')
if __name__=='__main__': run(sys.argv[1])
