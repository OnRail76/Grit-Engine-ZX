"""Original host-side 128K tools. No game code or assets imported."""
from dataclasses import dataclass
from core.formats import screen_addr, attribute_addr
BANK_BYTES = 16384
SCREEN_BYTES = 6912
ASSET_BANKS = (0, 1, 3, 4, 6)

def shadow_page(page):
    if page not in (0x07, 0x17, 0x0d, 0x1d):
        raise ValueError("not a draw-page state")
    return page ^ 0x0a

def pack_banks(assets, banks=ASSET_BANKS):
    """Deterministic first-fit, no asset may cross a bank; no silent overflow."""
    banks = tuple(banks)
    if len(set(banks)) != len(banks) or any(b not in ASSET_BANKS for b in banks):
        raise ValueError("invalid bank list")
    data = {b: bytearray() for b in banks}
    index = {}
    for name, blob in assets.items():
        blob = bytes(blob)
        if not blob or len(blob) > BANK_BYTES:
            raise ValueError("invalid size: " + name)
        for bank, buf in data.items():
            if len(buf) + len(blob) <= BANK_BYTES:
                index[name] = (bank, len(buf), len(blob))
                buf.extend(blob)
                break
        else:
            raise ValueError("asset banks exhausted: " + name)
    return {b: bytes(v) for b, v in data.items()}, index

def pack_map9(ids):
    """Little-endian bitstream; exact 9-bit tile indices, 0..511."""
    acc = bits = 0
    out = bytearray()
    for i in ids:
        if not 0 <= i < 512:
            raise ValueError("tile ID out of range")
        acc |= i << bits
        bits += 9
        while bits >= 8:
            out.append(acc & 255)
            acc >>= 8
            bits -= 8
    if bits:
        out.append(acc)
    return bytes(out)

def unpack_map9(data, count):
    if count < 0 or len(data) != (count * 9 + 7) // 8:
        raise ValueError("map length")
    value = int.from_bytes(data, "little")
    if value >> (count * 9):
        raise ValueError("nonzero padding")
    return [(value >> (9*i)) & 511 for i in range(count)]

def reduce_tiles(tiles, limit, max_error=0):
    """Bounded Hamming approximation; lossless by default. Returns errors."""
    if not 1 <= limit <= 512 or not 0 <= max_error <= 64:
        raise ValueError("bad tile budget")
    bank, ids, errors = [], [], []
    for tile in tiles:
        tile = bytes(tile)
        if len(tile) != 8:
            raise ValueError("tile must be 8 bytes")
        if tile in bank:
            i, error = bank.index(tile), 0
        elif len(bank) < limit:
            i, error = len(bank), 0
            bank.append(tile)
        else:
            error, i = min((sum((a^b).bit_count() for a,b in zip(tile,t)),j)
                           for j,t in enumerate(bank))
            if error > max_error:
                raise ValueError("tile approximation exceeds error budget")
        ids.append(i)
        errors.append(error)
    return bank, ids, errors

def preshift_masked(ink, keep, width, shifts=(0,4), mirror=False):
    """Rows MSB first, byte-aligned width; returns interleaved AND/OR runs.
    A keep bit of 1 is transparent. Opaque paper has keep=0, ink=0.
    """
    if width <= 0 or width % 8 or not ink or len(ink) != len(keep):
        raise ValueError("invalid dimensions")
    n = width // 8
    if len(ink) % n or any(a & b for a,b in zip(ink,keep)):
        raise ValueError("invalid mask")
    if any(s not in range(8) for s in shifts):
        raise ValueError("bad shift")
    def flip(v):
        return int(f"{v:0{width}b}"[::-1],2) if mirror else v
    out = {}
    for s in shifts:
        size = n + bool(s)
        rows = bytearray()
        for i in range(0,len(ink),n):
            a = flip(int.from_bytes(ink[i:i+n],"big"))
            opaque = flip(((1<<width)-1)^int.from_bytes(keep[i:i+n],"big"))
            offset = size*8-width-s
            a <<= offset
            opaque <<= offset
            k = ((1<<(size*8))-1)^opaque
            for m,p in zip(k.to_bytes(size,"big"),a.to_bytes(size,"big")):
                rows.extend((m,p))
        out[s] = bytes(rows)
    return out

@dataclass(frozen=True)
class Rect:
    x: int
    y: int
    w: int
    h: int
    def cells(self):
        if self.w <= 0 or self.h <= 0:
            return set()
        return {(x,y) for y in range(max(0,self.y//8),min(24,(self.y+self.h+7)//8))
                      for x in range(max(0,self.x//8),min(32,(self.x+self.w+7)//8))}

class ShadowModel:
    """Reference compositor. Independent dirty history for each physical screen."""
    def __init__(self, background):
        if len(background)!=SCREEN_BYTES:
            raise ValueError("SCR must be 6912 bytes")
        self.bg = bytes(background)
        self.screens = {5:bytearray(background),7:bytearray(background)}
        self.dirty = {5:set(),7:set()}
        self.visible = 5
    @property
    def hidden(self):
        return 12-self.visible
    def begin(self, background=None):
        b=self.hidden
        if background is not None:
            if len(background)!=SCREEN_BYTES:
                raise ValueError("SCR must be 6912 bytes")
            if bytes(background)!=self.bg:
                self.bg=bytes(background)
                for k in self.dirty:
                    self.dirty[k]={(x,y) for y in range(24) for x in range(32)}
        for x,y in self.dirty[b]:
            for dy in range(8):
                p=screen_addr(8*y+dy,x)-0x4000
                self.screens[b][p]=self.bg[p]
            p=attribute_addr(8*y,x)-0x4000
            self.screens[b][p]=self.bg[p]
        self.dirty[b].clear()
    def draw(self,x,y,width,rows):
        """x is byte column, y pixel row, width bytes; rows keep/ink pairs."""
        if width<=0 or len(rows)%(width*2):
            raise ValueError("invalid run dimensions")
        h=len(rows)//(width*2)
        buf=self.screens[self.hidden]
        for j in range(h):
            for i in range(width):
                k,a=rows[2*(j*width+i):2*(j*width+i)+2]
                if k&a:
                    raise ValueError("mask overlaps ink")
                if 0<=x+i<32 and 0<=y+j<192:
                    p=screen_addr(y+j,x+i)-0x4000
                    buf[p]=(buf[p]&k)|a
        self.dirty[self.hidden].update(Rect(x*8,y,width*8,h).cells())
    def present(self):
        self.visible=self.hidden
        return bytes(self.screens[self.visible])

def depth_order(actors):
    """Stable order by foot Y, independent of jump height."""
    return sorted(actors,key=lambda a:a["feet_y"])

def animation_origin(anchor_x,feet_y,pivot_x,pivot_y,jump=0):
    return anchor_x-pivot_x,feet_y-pivot_y-jump

def hit(attacker,target,reach,depth_tolerance):
    """Separate horizontal range, depth, facing, and invulnerability."""
    if reach<0 or depth_tolerance<0:
        raise ValueError("invalid hitbox")
    dx=target["x"]-attacker["x"]
    return (not target.get("invulnerable",False)
            and abs(target["feet_y"]-attacker["feet_y"])<=depth_tolerance
            and 0<=dx*attacker["facing"]<=reach
            and not target.get("dead",False))

class Wave:
    """Data-driven reference director; default capacity reflects 60 CENT, not Santa."""
    def __init__(self, count, capacity=4):
        if count<0 or capacity<1:
            raise ValueError("invalid wave")
        self.remaining=count
        self.capacity=capacity
        self.active={}
        self.serial=0
    def refill(self):
        result=[]
        while self.remaining and len(self.active)<self.capacity:
            i=self.serial
            self.serial+=1
            self.remaining-=1
            self.active[i]=i%2
            result.append((i,i%2))
        return result
    def defeated(self,actor):
        del self.active[actor]
    @property
    def locked(self):
        return bool(self.remaining or self.active)

def ay_mix(music, effect=None):
    """14-register AY frame, SFX overlay on C only; no music clock reset."""
    if len(music)!=14:
        raise ValueError("AY frame length")
    out=bytearray(music)
    if effect is not None:
        period,noise,volume,tone_on,noise_on=effect
        if not 0<=period<=4095 or not 0<=noise<=31 or not 0<=volume<=15:
            raise ValueError("AY effect range")
        out[4]=period&255
        out[5]=period>>8
        out[6]=noise # shared noise generator; A/B noise users are affected
        out[7]=(out[7]&~0x24)|(0 if tone_on else 4)|(0 if noise_on else 32)
        out[10]=volume
    return bytes(out)

def disk_plan(block_sizes, reserved=1, cylinders=80, heads=2, sectors=9):
    """Geometry/overflow validator for 512-byte sectors; not a +3 loader."""
    if min(cylinders,heads,sectors)<1 or reserved<0:
        raise ValueError("geometry")
    total=cylinders*heads*sectors
    cursor=reserved
    if cursor>total:
        raise ValueError("reserved sectors overflow")
    result=[]
    for size in block_sizes:
        if size<=0:
            raise ValueError("empty block")
        count=(size+511)//512
        if cursor+count>total:
            raise ValueError("disk capacity exceeded")
        result.append((cursor,count))
        cursor+=count
    return result
