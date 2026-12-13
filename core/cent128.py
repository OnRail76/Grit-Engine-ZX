"""Reusable 60 CENT V0.28-compatible host codecs and memory allocator.

Formats match FASE1/src/assets_zx.py and music11.py; no game data.
"""
import struct
from collections import defaultdict

def compact_map(rows):
    """Deduplicate rows: 128 low bytes + 16 MSB-first high-bit bytes."""
    chunks, offsets = [], []
    for row in rows:
        row = tuple(row)
        if len(row) != 128 or any(not 0 <= t < 512 for t in row):
            raise ValueError("128 9-bit tiles per row required")
        high = bytes(sum((row[i+j]>>8) << (7-j) for j in range(8))
                     for i in range(0,128,8))
        b = bytes(t&255 for t in row)+high
        if b not in chunks:
            chunks.append(b)
        offsets.append(chunks.index(b)*144)
    return b"".join(chunks), offsets

def expand_map(data, offsets):
    out=[]
    for o in offsets:
        if o<0 or o%144 or o+144>len(data):
            raise ValueError("invalid row pointer")
        out.append([data[o+i] | (((data[o+128+i//8]>>(7-i%8))&1)<<8)
                    for i in range(128)])
    return out

def encode_sprite(ink, mask, width, shift=0):
    """Exact 60 CENT row-span record: u16 length, count, skip, AND/OR pairs.
    Width 56 uses 4px left padding; all widths have one extra byte.
    """
    if width<=0 or width%8 or shift not in (0,4) or not ink or len(ink)!=len(mask):
        raise ValueError("bad sprite")
    n=width//8
    if len(ink)%n or any(a&b for a,b in zip(ink,mask)):
        raise ValueError("invalid AND mask")
    pad=4 if width==56 else 0
    size=n+1+2*pad//8
    tail=8+pad-shift
    out=bytearray()
    for i in range(0,len(ink),n):
        a=int.from_bytes(ink[i:i+n],"big")<<tail
        opaque=(((1<<width)-1)^int.from_bytes(mask[i:i+n],"big"))<<tail
        k=((1<<(size*8))-1)^opaque
        ar=a.to_bytes(size,"big")
        kr=k.to_bytes(size,"big")
        nz=[j for j,v in enumerate(kr) if v!=255]
        if not nz: out.append(0); continue
        lo,hi=nz[0],nz[-1]+1
        out.extend((hi-lo,lo))
        for m,p in zip(kr[lo:hi],ar[lo:hi]): out.extend((m,p))
    if len(out)>65535: raise ValueError("record too large")
    return struct.pack("<H",len(out))+out

def decode_sprite(record, width_bytes, height):
    if len(record)<2 or int.from_bytes(record[:2],"little")!=len(record)-2:
        raise ValueError("record length")
    if width_bytes<1 or height<1: raise ValueError("dimensions")
    p=2; out=bytearray()
    for _ in range(height):
        if p>=len(record): raise ValueError("missing row")
        n=record[p]; p+=1
        row=bytearray(b"\xff\0"*width_bytes)
        if n:
            if p>=len(record): raise ValueError("missing skip")
            skip=record[p]; p+=1
            if skip+n>width_bytes or p+2*n>len(record): raise ValueError("span bounds")
            span=record[p:p+2*n]; p+=2*n
            if any(k&a for k,a in zip(span[::2],span[1::2])): raise ValueError("mask overlaps")
            row[2*skip:2*(skip+n)]=span
        out.extend(row)
    if p!=len(record): raise ValueError("trailing sprite bytes")
    return bytes(out)

def pack_frames(frames, bank0=b"", resident=b"", resident_limit=5120):
    """Best-fit decreasing, deduplicate identical records. Bank7 starts at DB00.
    Bank2 is fixed resident data at A200, NOT a free paging bank.
    """
    banks={k:bytearray() for k in (0,1,3,4,6,7,2)}
    banks[0].extend(bank0); banks[7].extend(bytes(6912)); banks[2].extend(resident)
    if len(bank0)>16384 or not 0<=resident_limit<=0x1600 or len(resident)>resident_limit:
        raise ValueError("reserved region overflow")
    loc={}
    for b in sorted(set(map(bytes,frames.values())),key=lambda b:(-len(b),b)):
        if not b: raise ValueError("empty record")
        avail=[(16384-len(v)-len(b),k) for k,v in banks.items()
               if k!=2 and len(v)+len(b)<=16384]
        if not avail and len(banks[2])+len(b)<=resident_limit:
            avail=[(resident_limit-len(banks[2])-len(b),2)]
        if not avail: raise ValueError("sprite bank capacity")
        _,k=min(avail)
        loc[b]=(k,(0xa200 if k==2 else 0xc000)+len(banks[k]))
        banks[k].extend(b)
    return {k:bytes(v) for k,v in banks.items()}, {n:loc[bytes(b)] for n,b in frames.items()}

def encode_ay(rows):
    """11 regs/tick. Two 4-byte tone records and one 8-byte drum record.
    Returns tables and 3-byte row indices as used by music11.pack.
    """
    tones, drums, out=[],[],bytearray()
    def idx(table,b):
        if b not in table:
            if len(table)>=256: raise ValueError("AY dictionary overflow")
            table.append(b)
        return table.index(b)
    for r in rows:
        r=bytes(r)
        if len(r)!=11: raise ValueError("AY row must be 11 bytes")
        out.extend((idx(tones,r[:2]+r[8:9]+b"\0"),
                    idx(tones,r[2:4]+r[9:10]+b"\0"),
                    idx(drums,r[4:8]+r[10:11]+b"\0"*3)))
    return b"".join(tones),b"".join(drums),bytes(out)

def decode_ay(tones,drums,indices):
    if len(tones)%4 or len(drums)%8 or len(indices)%3:
        raise ValueError("invalid AY dictionary")
    out=bytearray()
    for i in range(0,len(indices),3):
        a,b,c=indices[i:i+3]; a*=4; b*=4; c*=8
        if max(a,b)+4>len(tones) or c+8>len(drums):
            raise ValueError("AY dictionary index")
        out.extend(tones[a:a+2]+tones[b:b+2]+drums[c:c+4]+tones[a+2:a+3]+tones[b+2:b+3]+drums[c+4:c+5])
    return bytes(out)

def unpack_intro(stream, expected):
    """Strict decoder for original intro21 LZ/RLE format, bounded output."""
    out=bytearray(); p=0
    while p<len(stream):
        t=stream[p]; p+=1
        if not t:
            if p!=len(stream) or len(out)!=expected: raise ValueError("intro length")
            return bytes(out)
        if t<64:
            if p+t>len(stream): raise ValueError("literal truncated")
            out.extend(stream[p:p+t]); p+=t
        elif t<128:
            if p==len(stream): raise ValueError("run truncated")
            out.extend(bytes([stream[p]])*(t-61)); p+=1
        else:
            if p+2>len(stream): raise ValueError("offset truncated")
            off=int.from_bytes(stream[p:p+2],"little",signed=True); p+=2
            if off>=0 or -off>len(out): raise ValueError("bad offset")
            for _ in range(t-125): out.append(out[off])
        if len(out)>expected: raise ValueError("intro overflow")
    raise ValueError("missing terminator")

def pack_intro(data):
    """60 CENT's lossless 63 literal / 66 run / 130 match stream."""
    data=bytes(data)
    seen=defaultdict(list); out=bytearray(); literals=bytearray(); i=0
    def flush():
        if literals: out.append(len(literals)); out.extend(literals); literals.clear()
    while i<len(data):
        best=0; pos=0; key=data[i:i+3]
        if len(key)==3:
            for j in reversed(seen[key]):
                if i-j>32768: break
                k=3
                while k<min(130,len(data)-i) and data[j+k]==data[i+k]: k+=1
                if k>best: best=k; pos=j
                if k==130: break
        run=1
        while run<min(66,len(data)-i) and data[i+run]==data[i]: run+=1
        if run>=3 and run>=best-1:
            flush(); out.extend((64+run-3,data[i])); n=run
        elif best>=4:
            flush(); out.append(128+best-3); out.extend(((pos-i)&65535).to_bytes(2,"little")); n=best
        else:
            literals.append(data[i]); n=1
            if len(literals)==63: flush()
        for j in range(i,i+n): seen[data[j:j+3]].append(j)
        i+=n
    flush(); out.append(0); return bytes(out)
