"""Original 8x8 cell bands and compact independent terrain profiles."""
from core.formats import screen_addr

BAND_BYTES=288

def _tile(tile):
    tile=bytes(tile)
    if len(tile)!=9: raise ValueError("8 bitmap bytes + attribute")
    return tile

def compose_band(base,overlay=None,selectors=None,attributes=None):
    """32 tiles; optional per-column overlay and 8-bit select masks.
    Attributes are explicit (one colour per ULA cell, not two colours).
    None overlay uses the base unchanged; missing attr uses base attr.
    """
    base=tuple(map(_tile,base))
    if len(base)!=32: raise ValueError("32 tiles per band")
    overlay=base if overlay is None else tuple(map(_tile,overlay))
    selectors=bytes(32) if selectors is None else bytes(selectors)
    attributes=bytes(t[8] for t in base) if attributes is None else bytes(attributes)
    if len(overlay)!=32 or len(selectors)!=32 or len(attributes)!=32:
        raise ValueError("32 columns")
    out=bytearray(BAND_BYTES)
    for x,(a,b,m) in enumerate(zip(base,overlay,selectors)):
        for y in range(8):
            out[y*32+x]=(a[y]&(~m&255))|(b[y]&m)
        out[256+x]=attributes[x]
    return bytes(out)

def band_addresses(bands,screen_base=0x4000):
    """9 destinations per requested band; normal or 128K shadow screen."""
    if screen_base not in (0x4000,0xc000): raise ValueError("screen base")
    bands=tuple(bands)
    if len(set(bands))!=len(bands) or any(not 0<=b<24 for b in bands):
        raise ValueError("distinct bands in 0..23")
    delta=screen_base-0x4000
    return tuple(a for b in bands for a in
                 [*(screen_addr(b*8+y)+delta for y in range(8)),screen_base+6144+b*32])

def present_bands(screen,bands,data):
    bands=tuple(bands);data=bytes(data);out=bytearray(screen)
    if len(out)!=6912 or len(data)!=len(bands)*BAND_BYTES: raise ValueError("size")
    for i,address in enumerate(band_addresses(bands)):
        off=address-0x4000
        out[off:off+32]=data[i*32:(i+1)*32]
    return bytes(out)

def pack_ground(heights):
    """Independent 16x8 terrain tile, 4 subcolumns x 4 pixels."""
    h=tuple(heights)
    if len(h)!=4 or any(not isinstance(v,int) or not 0<=v<=8 for v in h):
        raise ValueError("four heights in 0..8")
    return bytes((h[0]*16+h[1],h[2]*16+h[3]))

def height_at(profile,x):
    p=bytes(profile)
    if len(p)!=2 or not 0<=x<16 or any(n>8 for b in p for n in (b>>4,b&15)):
        raise ValueError("profile or x")
    return (p[x//8]>>(0 if x&4 else 4))&15

def landing_y(tile_lookup,left,right,old_feet,new_feet):
    """Return first downward crossing of a surface or None.
    tile_lookup(tx,ty) supplies 2-byte profile or None; half-open X span.
    No upward blocking, wall response, slopes during walking or actor collision.
    """
    if left>=right: raise ValueError("empty actor footprint")
    if new_feet<old_feet: return None
    for ty in range((old_feet-8)//8,new_feet//8+1):
        surfaces=[]
        for x in range(left,right):
            profile=tile_lookup(x//16,ty)
            if profile is not None:
                h=height_at(profile,x%16)
                if h:
                    y=(ty+1)*8-h
                    if old_feet<=y<=new_feet: surfaces.append(y)
        if surfaces:return min(surfaces)
    return None

class ColumnRing:
    """Horizontal cell-ID stream without shifting retained cells.
    Physical rows are fixed; head is the logical left edge. One incoming ID
    per row; the consumer must use logical addressing, not a linear dump.
    Can represent terrain or decorative half-cell IDs independently.
    """
    def __init__(self,width,rows):
        if not 1<=width<=255: raise ValueError("width")
        self.width=width
        rows=tuple(bytes(r) for r in rows)
        if not 1<=len(rows)<=255 or any(len(r)!=width for r in rows):
            raise ValueError("row dimensions")
        self.data=bytearray(b''.join(rows));self.height=len(rows);self.head=0
    def advance(self,incoming):
        incoming=bytes(incoming)
        if len(incoming)!=self.height: raise ValueError("column height")
        for y,v in enumerate(incoming):self.data[y*self.width+self.head]=v
        self.head=(self.head+1)%self.width
    def row(self,y):
        if not 0<=y<self.height: raise ValueError("row")
        start=y*self.width;p=start+self.head
        return bytes(self.data[p:start+self.width]+self.data[start:p])

def wrapped_overlap(a,b,period):
    """Half-open AABBs (x,y,w,h) on a cylindrical horizontal world."""
    ax,ay,aw,ah=a;bx,by,bw,bh=b
    if period<=0 or not 1<=aw<=period or not 1<=bw<=period or ah<=0 or bh<=0:
        raise ValueError("invalid actor bounds")
    d=(bx-ax)%period
    return ay<by+bh and by<ay+ah and (d<aw or period-d<bw)
