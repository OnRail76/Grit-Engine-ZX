"""Experimental rolling scanline utilities, independent of game assets."""
def screen_address(y, x, base=0x4000):
    if not (0 <= y < 192 and 0 <= x < 32 and base in (0x4000,0xC000)):
        raise ValueError("outside ULA bitmap")
    return base + ((y & 192)<<5) + ((y & 7)<<8) + ((y & 56)<<2) + x

def row_table(rows, x, width=28, base=0x4000):
    if not 1 <= width <= 32 or not 0 <= x <= 32-width:
        raise ValueError("span outside ULA bitmap")
    rows=list(rows)
    if not 1 <= len(rows) <= 192 or len(rows)!=len(set(rows)):
        raise ValueError("invalid or duplicate rows")
    return b"".join(screen_address(y,x,base).to_bytes(2,"little") for y in rows)

def shift_row(row, n, incoming):
    """Shift left n pixels; incoming holds n new pixels in its low bits."""
    if not 1 <= len(row) <= 32 or n not in (1,2,4,8) or not 0 <= incoming < 1<<n:
        raise ValueError("invalid row/phase")
    return (((int.from_bytes(row,'big')<<n)|incoming)&((1<<(8*len(row)))-1)).to_bytes(len(row),'big')

def compose_row(tiles, phase, width):
    """Offline/host reference. tiles includes one extra lookahead byte."""
    if not 0 <= phase <= 7 or not 1 <= width <= 32 or len(tiles)<width+1:
        raise ValueError("invalid viewport")
    if phase==0: return bytes(tiles[:width])
    return bytes(((tiles[x]<<phase)|(tiles[x+1]>>(8-phase)))&255 for x in range(width))

def phase_cache(tiles, phases=(0,2,4,6)):
    """Generate phase planes from arbitrary original tile rows, never game art."""
    if not tiles: raise ValueError("no rows")
    width=len(tiles[0])-1
    if any(len(r)!=width+1 for r in tiles): raise ValueError("ragged rows")
    return {p:b"".join(compose_row(r,p,width) for r in tiles) for p in phases}

def aabb(ax,ay,aw,ah,bx,by,bw,bh):
    """Half-open hitboxes with signed coordinates, avoid 8-bit wrap."""
    if min(aw,ah,bw,bh)<=0: return False
    return ax<bx+bw and bx<ax+aw and ay<by+bh and by<ay+ah

def ay_delta(previous, current):
    """Produce changed AY registers 0..13. Envelope register 13 is explicit
    retrigger-only: caller uses separate command when same value must restart."""
    if len(previous)!=14 or len(current)!=14: raise ValueError("14 AY registers")
    return [(i,v) for i,v in enumerate(current) if previous[i]!=v]

class TimedEvents:
    """Host-side reference for a bounded wave director. No skipped event when
    several become due at once; call again on next tick to drain backlog."""
    def __init__(self, events):
        self.events=tuple(events)
        if any(len(e)!=3 or not 0<=e[0]<=65535 or not 0<=e[1]<=255 or not 0<=e[2]<=255 for e in self.events):
            raise ValueError("expected (tick, opcode, argument)")
        if any(a[0]>b[0] for a,b in zip(self.events,self.events[1:])):
            raise ValueError("events must be ordered")
        self.index=0
        self.last_tick=-1
    def due(self, tick, limit=4):
        if not self.last_tick<=tick<=65535 or not 1<=limit<=255:
            raise ValueError("invalid tick or budget")
        self.last_tick=tick
        result=[]
        while self.index<len(self.events) and len(result)<limit and self.events[self.index][0]<=tick:
            result.append(self.events[self.index])
            self.index+=1
        return result
