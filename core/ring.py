"""Portable host reference for a duplicated vertical scanline ring."""
from dataclasses import dataclass

class MirroredRows:
    """192-visible-line default, one guard row; scrolling inserts top row.
    Duplicated storage gives a contiguous viewport across circular wrap.
    Caller must not draw moving actors into this clean background.
    """
    def __init__(self,width=24,height=192,initial=None):
        if not 1<=width<=32 or not 1<=height<=192:
            raise ValueError("invalid ring geometry")
        self.width=width
        self.height=height
        self.capacity=height+1
        self.pitch=width*self.capacity
        self.head=0
        self.buffer=bytearray(2*self.pitch)
        if initial is not None:
            if len(initial)!=width*height: raise ValueError("wrong initial size")
            self.buffer[:len(initial)]=initial
            self.buffer[self.pitch:self.pitch+len(initial)]=initial
    def push_top(self,row):
        if len(row)!=self.width: raise ValueError("wrong row width")
        self.head=(self.head-1)%self.capacity
        p=self.head*self.width
        self.buffer[p:p+self.width]=row
        self.buffer[p+self.pitch:p+self.pitch+self.width]=row
    def view(self):
        p=self.head*self.width
        return bytes(self.buffer[p:p+self.width*self.height])
    def restore(self,target,x,y,width,height):
        if len(target)!=self.width*self.height:raise ValueError("invalid target")
        x0=max(0,x);y0=max(0,y);x1=min(self.width,x+width);y1=min(self.height,y+height)
        if width<=0 or height<=0 or x1<=x0 or y1<=y0:return
        base=self.head*self.width
        for line in range(y0,y1):
            o=line*self.width+x0
            target[o:o+x1-x0]=self.buffer[base+o:base+o+x1-x0]

def tile_scanline(tiles,indices,row,width_bytes=2,height=16):
    """Gather a line from row-major tiles; validates every index and length."""
    if not 1<=width_bytes<=4 or not 1<=height<=32 or not 0<=row<height:
        raise ValueError("invalid tile row")
    out=bytearray()
    for i in indices:
        if not 0<=i<len(tiles) or len(tiles[i])!=width_bytes*height:
            raise ValueError("invalid tile")
        o=row*width_bytes
        out.extend(tiles[i][o:o+width_bytes])
    return bytes(out)

@dataclass(frozen=True)
class DirtyRect:
    x:int
    y:int
    width:int
    height:int

def dirty_rows(rects,width=24,height=192):
    """Union of byte intervals on each clipped scanline, no duplicate writes.
    Return triples (y, start, end-exclusive).
    """
    rows={}
    for r in rects:
        if r.width<=0 or r.height<=0:continue
        lo=max(0,r.x);hi=min(width,r.x+r.width)
        if lo>=hi:continue
        for y in range(max(0,r.y),min(height,r.y+r.height)):
            rows.setdefault(y,[]).append((lo,hi))
    out=[]
    for y,spans in sorted(rows.items()):
        spans.sort();l,h=spans[0]
        for a,b in spans[1:]:
            if a<=h:h=max(h,b)
            else:out.append((y,l,h));l,h=a,b
        out.append((y,l,h))
    return out
