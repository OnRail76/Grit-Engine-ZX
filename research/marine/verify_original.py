"""Private snapshot input only. Produces numeric test results, no game data."""
import json,sys,random
from skoolkit.snapshot import Snapshot
from skoolkit.simutils import from_snapshot
from skoolkit.simulator import Simulator

def verify(path):
    rng=random.Random(274); checks=0; measures={}
    def setup():
        s=from_snapshot(Simulator,Snapshot.get(path))
        return s,s.memory,s.registers
    def write(m,a,data):
        for i,b in enumerate(data):m[a+i]=b
    def read(m,a,n):return bytes(m[a+i] for i in range(n))
    # Execute the compositing inner path only, ending before colour handling.
    for mask in (0,15,240,255,85,170):
        for _ in range(8):
            s,m,r=setup()
            a,b=rng.randbytes(8),rng.randbytes(8)
            write(m,0x8000,a);write(m,0x8100,b)
            r[4:8]=[0x80,0,0x81,0];r[3]=mask
            r[10:12]=[0x91,0x80]
            t=r[25];s.run(start=0xbbf7,stop=0xbc3f)
            assert bytes(m[0x9100+32*i] for i in range(8))==bytes((x&mask)|(y&~mask) for x,y in zip(a,b))
            measures['blend_8_pixels']=r[25]-t;checks+=1
    # Native presentation inner path uses SP as address-table cursor.
    for _ in range(4):
        s,m,r=setup(); payload=rng.randbytes(4608);initial=rng.randbytes(6912)
        write(m,0xee00,payload);write(m,0x4000,initial)
        expect=bytearray(initial)
        table=[m[0xbd55+i*2]+256*m[0xbd56+i*2] for i in range(144)]
        computed=[a for g in range(16) for a in
                 [*(0x4000+((g*8+y)&192)*32+((g*8+y)&7)*256+((g*8+y)&56)*4 for y in range(8)),0x5800+g*32]]
        assert table==computed
        for i,a in enumerate(table): expect[a-0x4000:a-0x4000+32]=payload[i*32:(i+1)*32]
        oldsp=r[12];t=r[25];s.run(start=0xbc7c,stop=0xc1c1)
        assert r[12]==oldsp and read(m,0x4000,6912)==bytes(expect)
        measures['present_16_bands']=r[25]-t;checks+=1
    # The geometry lookup uses two packed bytes per half of a map entry.
    for _ in range(64):
        s,m,r=setup()
        x=rng.randrange(2048);idx=rng.randrange(64);p,q=rng.randrange(256),rng.randrange(256)
        m[0xd100+(x>>2)]=idx
        write(m,0xd000+4*idx+(x&2),[p,q])
        r[6:8]=[x>>8,x&255];r[12]=0x8ff0;write(m,0x8ff0,[0,0x8f])
        t=r[25];s.run(start=0xbe75,stop=0x8f00)
        hi,lo=p>>4,p&15
        b=0 if hi==0 else 55 if hi==15 else hi+24
        c=b if lo==15 else lo+24 if lo else 0
        d,e=(n+9 if n else 0 for n in (q>>4,q&15))
        assert list(r[2:6])==[b,c,d,e]
        measures['geometry_lookup_min']=min(measures.get('geometry_lookup_min',10**9),r[25]-t)
        measures['geometry_lookup_max']=max(measures.get('geometry_lookup_max',0),r[25]-t)
        checks+=1
    # One coarse scroll updates both packed tile-ID layers, not a bitmap.
    for start in (0,1,7,31,255,1023,2047):
        s,m,r=setup()
        data=rng.randbytes(2048);write(m,0x5c00,data)
        write(m,0xb06f,start.to_bytes(2,'little'))
        r[12]=0x8ff0;write(m,0x8ff0,[0,0x8f])
        t=r[25];s.run(start=0xba50,stop=0x8f00)
        got=read(m,0x5c00,2048)
        for offset,stride,rows in ((0,32,32),(1024,64,16)):
            for y in range(rows):
                i=offset+y*stride
                assert got[i:i+stride-1]==data[i+1:i+stride]
        assert int.from_bytes(read(m,0xb06f,2),'little')==(start+1)%2048
        measures['coarse_scroll_min']=min(measures.get('coarse_scroll_min',10**9),r[25]-t)
        measures['coarse_scroll_max']=max(measures.get('coarse_scroll_max',0),r[25]-t)
        checks+=1
    # Two actor bounds in circular 2048-column world. C=1 means overlap.
    for _ in range(128):
        s,m,r=setup()
        x1=rng.randrange(2048);dx=rng.randrange(-40,41);x2=(x1+dx)%2048
        y1=64;dy=rng.randrange(-40,41);y2=y1+dy
        w1,h1,w2,h2=rng.choices(range(1,33),k=4)
        for addr,x,y,w,h in ((0x8000,x1,y1,w1,h1),(0x8100,x2,y2,w2,h2)):
            write(m,addr,[w,h]);write(m,addr+10,x.to_bytes(2,'little'));m[addr+12]=y
        r[8:12]=[0x80,0,0x81,0];r[12]=0x8ff0;write(m,0x8ff0,[0,0x8f])
        t=r[25];s.run(start=0xabf2,stop=0x8f00)
        assert bool(r[1]&1)==(-w2<dx<w1 and -h2<dy<h1)
        measures['actor_overlap_min']=min(measures.get('actor_overlap_min',10**9),r[25]-t)
        measures['actor_overlap_max']=max(measures.get('actor_overlap_max',0),r[25]-t)
        checks+=1
    return {'checks':checks,'nominal_tstates':measures}
if __name__=='__main__':print(json.dumps(verify(sys.argv[1]),indent=2))
