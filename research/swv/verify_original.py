"""Private isolated checks on the supplied 128K snapshot. No game code copied."""
import sys
from random import Random
from skoolkit.simulator import Simulator
from skoolkit.simutils import from_snapshot
from skoolkit.snapshot import Snapshot

def run(path):
    snap=Snapshot.get(path);rng=Random(76)
    def init():
        s=from_snapshot(Simulator,snap);m=s.memory
        def read(a,n):return bytes(m[a+i] for i in range(n))
        def write(a,v):
            for i,b in enumerate(v):m[a+i]=b
        write(0xb0a0,b'\x00\xbf');s.registers[12]=0xb0a0
        return s,m,read,write
    s,m,read,write=init()
    pairs=[int.from_bytes(read(0xb7f5+i*2,2),'little') for i in range(192)]
    assert len(set(pairs))==192 and all(0x4000<=p<=0x57e8 for p in pairs)
    write(0x8000,rng.randbytes(0x2f00));write(0x4000,b'\xa7'*6912)
    write(0xb2c2,b'\x3c\x80');m[0xb2a6]=2;m[0xb1fc]=1
    expect=bytearray(read(0x4000,6912))
    for y,d in enumerate(pairs):expect[d-0x4000:d-0x4000+24]=read(0x8044+y*32,24)
    t0=s.registers[25];s.run(start=0xc0d3,stop=0xbf00)
    assert read(0x4000,6912)==bytes(expect)
    print('Original 192 x 24 presentation verified; T-states:',s.registers[25]-t0)
    s,m,read,write=init()
    def put(a,v):write(a,v.to_bytes(2,'little'))
    def word(a):return int.from_bytes(read(a,2),'little')
    put(0xb2c2,0x981c);put(0xb214,0);m[0xb299]=193;m[0xb1fc]=0
    for i in range(1,391):
        s.registers[12]=0xb0a0;put(0xb0a0,0xbf00)
        s.run(start=0xc12c,stop=0xbf00)
        assert word(0xb214)==i and word(0xb2c2)==0x981c-32*(i%193) and m[0xb299]==193-i%193
    print('Original: 390 pointer steps, two wraps verified')
    for trial in range(32):
        s,m,read,write=init();m.out7ffd(3)
        h=1+trial%26;bg=rng.randbytes(32*h);keep=rng.randbytes(h*4)
        ink=bytes(a&~b for a,b in zip(rng.randbytes(h*4),keep))
        write(0x9000,bg);write(0xc000,bytes(x for t in zip(keep,ink) for x in t))
        write(0xb2ce,b'\x90\xb0');write(0xb090,b'\x00\x00\x00\x00\x00\x08\x00\xbf')
        s.registers[4]=0x90;s.registers[5]=0;s.registers[6]=0xc0;s.registers[7]=0
        s.registers[8]=0xbe;s.registers[9]=0xca;s.registers[12]=28;s.registers[16]=h
        s.set_tracer(None);s.run(start=0xbeca,stop=0xbf00)
        expect=bytearray(bg)
        for y in range(h):
            for x in range(4):expect[y*32+x]=(bg[y*32+x]&keep[y*4+x])|ink[y*4+x]
        assert read(0x9000,len(bg))==bytes(expect)
    print('Original: 32 masked sprite checks passed')
    for trial in range(32):
        s,m,read,write=init();h=1+trial%26;w=3+trial%2
        bg=rng.randbytes(32*h);original=rng.randbytes(32*h);d=0x9000;src=d+0x1820
        write(d,bg);write(src,original);write(0xb5d5,bytes([0,0x90,w,h,0,0]))
        s.run(start=0xc15f,stop=0xbf00)
        expect=bytearray(bg)
        for y in range(h):expect[y*32:y*32+w]=original[y*32:y*32+w]
        assert read(d,len(bg))==bytes(expect)
    print('Original: 32 dirty-rectangle restorations verified')
if __name__=='__main__':run(sys.argv[1])
